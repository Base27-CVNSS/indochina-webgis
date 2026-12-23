"""The ground check: is a sheet's content where it should be, and is a blind click right? Never read by a run; it moves no sheet and changes no score.

  export VMA_MAIN=~/Work/Projects/vma-fresh-run/main
  python3 work/placement/score/ground.py match [N]     every blind point against today's rivers and hills (4 minutes; N sheets: a trial, not saved)
  python3 work/placement/score/ground.py tune | test   settle the setting on one half of the good sheets, score it once on the other
  python3 work/placement/score/ground.py look          pictures of the points over 600 m: old map, rivers as placed, at the click, at the match
  python3 work/placement/score/ground.py relief 1 3 6  those rows of `look` on the height map, for places with no usable river
  python3 work/placement/score/ground.py page          all pictures on one page

State (docs/research/remeasure-16.md): `test` FAILED, 6 of 140 wrong where 2% was allowed, so its verdicts are leads. `look` and `relief` are read by eye.
Data: OpenStreetMap water, Copernicus GLO-30, the blind points, the positions of the paper's run; all local. Library: river_check, river_sweep, click_referee."""
import contextlib, copy, io, json, sys, time
from multiprocessing import get_context
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(REPO / p) for p in ("docs/paper-placement/journal", "scripts/indochine100k", "work/placement")]
ARGS = sys.argv[1:]; sys.argv = ["x", "none"]
with contextlib.redirect_stdout(io.StringIO()): import results_numbers as N
import numpy as np, rasterio
from rasterio.windows import from_bounds
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from scipy.spatial import ConvexHull
import click_referee as C, river_sweep as RS
RC, B, RT, R, CELL = C.RC, C.B, C.RT, C.R, C.CELL
OUT = N.REPO / "work/indochine-100k/remeasure"; OUT.mkdir(exist_ok=True); (OUT / ".gitignore").write_text("*\n")
HALVES = (100, 150, 200); MODES = ("rivers", "hills", "sum"); RATIOS = (1.0, 1.05, 1.1, 1.15, 1.2, 1.3, 1.5)
LOOK = OUT / "look"; LOOK.mkdir(exist_ok=True); PX, HALF_M, SIDE = 12.0, 4000, 667   # pictures: m per pixel, half width m, pixels
font, small = (ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", z) for z in (20, 15))
BAD = {s for s, v in N.every.items() if N.err(v) > 600}; assert len(BAD) == 16
G = {}   # what the parallel workers share: water lines, their boxes, pictures, points

def surface(a, m, sub):
    """Match of window a against the reference at every shift, in standard deviations of the whole surface."""
    if m.mean() < .5 or a[m].std() < 1e-6 or sub.std() < 1e-6: return None
    a = np.where(m, a - a[m].mean(), 0).astype(np.float32); one = np.ones_like(a); sub = sub - sub.mean()
    num = fftconvolve(sub, a[::-1, ::-1], mode="valid"); s1 = fftconvolve(sub, one, mode="valid"); s2 = fftconvolve(sub * sub, one, mode="valid")
    var = s2 - s1 * s1 / a.size
    c = np.where(var > 1e-3 * var.max(), num / (np.sqrt(np.clip(var, 1e-9, None)) * np.sqrt((a * a).sum())), 0)
    return (c - c.mean()) / c.std()

def peak(c):
    if c is None: return None
    py, px = np.unravel_index(c.argmax(), c.shape); yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
    far = c[np.hypot(yy - py, xx - px) * CELL > 300].max()
    return [float((R - px) * CELL), float((py - R) * CELL), float(c[py, px] / max(far, 1e-6))]

def ann_of(s):
    ann = copy.deepcopy(N.A.L[N.ed[s]]["ann"][s]); item = ann["items"][0]; g = N.points[s]
    item["body"]["features"] = [{"type": "Feature", "properties": {"resourceCoords": list(x["pixel"])}, "geometry": {"type": "Point", "coordinates": list(x["lonlat"])}} for x in g]
    item["body"]["transformation"] = {"type": "thinPlateSpline"}
    p = np.array([x["pixel"] for x in g], float); p = p[ConvexHull(p).vertices]
    item["target"]["selector"]["value"] = '<svg><polygon points="' + " ".join(f"{a},{b}" for a, b in p) + '"/></svg>'
    return ann

def one(s):
    lines, box, pics, pts = G["d"]; ann = ann_of(s); warp = B.warp(ann)
    blue, inside, origin = RC.on_ground(ann, pics[s]); x0, y1 = origin; ny, nx = blue.shape
    fine = np.where(inside, np.clip(blue - ndi.gaussian_filter(blue, 2), 0, None), 0).astype(np.float32)
    ref = ndi.gaussian_filter(RC.draw_lines(lines, box, origin, blue.shape), 4); f, dog = C.hills(ann, pics[s], origin, blue.shape); rows = []
    for p in pts[s]:
        ours = RT.bonne(warp(np.array([p["pixel"]], float)))[0]; now = RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]
        cx, cy = int((ours[0] - x0) / CELL), int((y1 - ours[1]) / CELL); got = {}
        for h in HALVES:
            ys, xs = slice(max(0, cy - h), min(ny, cy + h)), slice(max(0, cx - h), min(nx, cx + h)); m = inside[ys, xs]
            if min(m.shape) < .65 * h: continue
            S = (slice(ys.start, ys.stop + 2 * R), slice(xs.start, xs.stop + 2 * R)); k = (h / 200) ** 2
            wet = (fine[ys, xs] > .03).sum() >= 300 * k and (ref[S] > .02).sum() >= 1500 * k
            r = surface(fine[ys, xs], m, ref[S]) if wet else None; t = surface(f[ys, xs], m, dog[S])
            both = r + t if r is not None and t is not None else None
            got[h] = {"rivers": peak(r), "hills": peak(t), "sum": peak(both)}
        rows.append(dict(sheet=s, name=N.name[s], ed=N.ed[s], pixel=list(p["pixel"]), folder=p["folder"], click=[round(float(v), 1) for v in ours - now], got=got))
    return rows

def points():
    pts = {}
    for fo in (*C.FOLDERS, "blind-survey"):
        for s, v in json.loads((N.A.ROOT / fo / "points.json").read_text())["sheets"].items():
            if s in N.edge and s in N.A.L[N.ed[s]]["ann"]:
                for p in v["pairs"]:
                    if all(np.hypot(*np.subtract(p["pixel"], q["pixel"])) > 5 for q in pts.get(s, [])): pts.setdefault(s, []).append({**p, "folder": fo})
    return pts

def rows_(): return json.loads((OUT / "match.json").read_text())
size = lambda v: float(np.hypot(*v[:2]))
def said(r, h, mode, q):
    a = (r["got"].get(str(h)) or {}).get(mode); return None if a is None or a[2] < q else a[:2]
def verdict(e, click):
    d = size(np.subtract(e, click)); return "right" if d <= 400 else "wrong" if d > 600 else "between"
def halves(rows):
    names = sorted({r["sheet"] for r in rows} - BAD); np.random.default_rng(221).shuffle(names); return set(names[::2]), set(names[1::2])
def score(rows, setting, plants):
    e = [said(r, *setting) for r in rows]; k = [i for i, x in enumerate(e) if x is not None]; v = [verdict(e[i], rows[i]["click"]) for i in k]; w = [verdict(e[i], plants[i]) for i in k]
    return dict(points=len(rows), answers=len(k), false=v.count("wrong"), off300=sum(size(np.subtract(e[i], rows[i]["click"])) > 300 for i in k), plants_wrong=w.count("wrong"), plants_right=w.count("right"))
def split():
    rows = rows_(); D, T = halves(rows); far = [r["click"] for r in rows if size(r["click"]) > 600]; good = lambda S: [r for r in rows if r["sheet"] in S and size(r["click"]) <= 300]
    pl = lambda x, seed: [far[i] for i in np.random.default_rng(seed).integers(0, len(far), len(x))]
    return rows, (good(D), good(T)), pl

def match_all(only=None):
    """Every blind point against today's rivers and hills. only=N: the first N sheets, printed and not saved."""
    t = time.time(); _, lines, box, pics = RS.load(); pts = points(); G["d"] = lines, box, pics, pts
    todo = sorted(s for s in pts if s in pics); assert only or not (OUT / "match.json").exists(), "matched once: move match.json away first"; rows = []
    print("sheets", len(todo), "points", sum(map(len, pts.values())), flush=True)
    with get_context("fork").Pool(4) as pool:
        for n, r in enumerate(pool.imap_unordered(one, todo[:only]), 1):
            rows += r
            if n % 25 == 0: print(n, "of", len(todo), f"{time.time()-t:.0f}s", flush=True)
    rows.sort(key=lambda r: (r["ed"], r["name"], r["pixel"]))
    if not only: (OUT / "match.json").write_text(json.dumps(rows, ensure_ascii=False))
    return rows

def tune():
    """Choose the setting on the first half of the good sheets."""
    rows, (dev, _), pl = split(); P = pl(dev, 1); res = []
    for h in HALVES:
        for m in MODES:
            for q in RATIOS:
                s = score(dev, (h, m, q), P); n = max(1, s["answers"]); s["ok"] = s["answers"] >= 30 and s["false"] / n <= .02 and s["plants_wrong"] / n >= .95; res.append(((h, m, q), s))
    ok = sorted((x for x in res if x[1]["ok"]), key=lambda x: (-x[1]["answers"], x[1]["false"]))
    for x in ok[:8] or sorted(res, key=lambda x: x[1]["false"] / max(1, x[1]["answers"]))[:12]: print(x)
    print("best answers of each mode at 1.1:", [x for x in res if x[0][2] == 1.1])
    if ok: (OUT / "frozen.json").write_text(json.dumps(ok[0][0])); print("FROZEN", ok[0][0])

def test():
    """Score the frozen setting once on the second half, then ask it about the sheets over 600 m."""
    assert not (OUT / "result.json").exists(), "tested once"
    rows, (_, tst), pl = split(); st = json.loads((OUT / "frozen.json").read_text()); s = score(tst, st, pl(tst, 2)); n = max(1, s["answers"])
    s["marks"] = {"answers 40%": s["answers"] / s["points"] >= .4, "false 2%": s["false"] / n <= .02, "plants 95%": s["plants_wrong"] / n >= .95}
    s["setting"] = st; print(s); bad = []
    for r in rows:
        if r["sheet"] in BAD:
            e = said(r, *st); bad.append(dict(name=r["name"], ed=r["ed"], pixel=r["pixel"], click=r["click"], says=e, verdict=e and verdict(e, r["click"])))
            print(r["name"], r["ed"], "| click", round(size(r["click"])), "| measured", e and round(size(e)), "| apart", e and round(size(np.subtract(e, r["click"]))), bad[-1]["verdict"])
    (OUT / "result.json").write_text(json.dumps(dict(test=s, bad=bad), ensure_ascii=False, indent=1))

def look():
    """Each far point four ways: the old map; today's rivers as placed, moved to the click, moved to the river match."""
    _, lines, box, pics = RS.load(); rows = [r for r in rows_() if r["sheet"] in BAD]; out = []
    for r in rows:
        if size(r["click"]) <= 600: continue
        ann = ann_of(r["sheet"]); warp = B.warp(ann); im = Image.open(pics[r["sheet"]]).convert("RGB"); k = im.width / ann["items"][0]["target"]["source"]["width"]; a = np.asarray(im)
        p = np.array(r["pixel"], float); u, v = np.meshgrid(np.linspace(-1100, 1100, 9), np.linspace(-1100, 1100, 9)); q = p + np.stack([u.ravel(), v.ravel()], 1); g = RT.bonne(warp(q)); o = RT.bonne(warp(p[None]))[0]
        back = np.linalg.lstsq(np.c_[(g - o) / 1e4, np.ones(len(g))], q, rcond=None)[0]
        X, Y = np.meshgrid(-HALF_M + PX * np.arange(SIDE), HALF_M - PX * np.arange(SIDE)); w = np.c_[X.ravel() / 1e4, Y.ravel() / 1e4, np.ones(X.size)] @ back * k
        base = Image.fromarray(np.stack([ndi.map_coordinates(a[..., c], [w[:, 1], w[:, 0]], order=1, mode="constant", cval=255).reshape(SIDE, SIDE) for c in range(3)], 2).astype(np.uint8))
        e, weak = said(r, 200, "rivers", 1.15), False
        if e is None:
            c = [x["rivers"] for x in r["got"].values() if x["rivers"]]; weak = True; e = max(c, key=lambda x: x[2])[:2] if c else None
        def panel(move, title, col=(225, 0, 0)):
            i = base.copy(); d = ImageDraw.Draw(i)
            if move is not None:
                lo, hi = o - HALF_M - np.array(move), o + HALF_M - np.array(move)
                for n in np.where((box[:, 0] < hi[0]) & (box[:, 2] > lo[0]) & (box[:, 1] < hi[1]) & (box[:, 3] > lo[1]))[0]:
                    z = lines[n] + np.array(move) - o; d.line([(float((x + HALF_M) / PX), float((HALF_M - y) / PX)) for x, y in z], fill=col, width=2)
            c = SIDE / 2; d.ellipse([c - 14, c - 14, c + 14, c + 14], outline=(0, 0, 0), width=3); d.rectangle([0, 0, SIDE, 28], fill="white"); d.text((6, 3), title, fill="black", font=font); return i
        ps = [panel(None, f"{r['name']} {r['ed']}: old map, your point"), panel((0, 0), "today's rivers, sheet as placed"), panel(r["click"], f"rivers moved to your click ({size(r['click']):.0f} m)")]
        ps.append(panel(e, f"rivers moved to river match ({size(e):.0f} m{', weak' if weak else ''})") if e else Image.new("RGB", (SIDE, SIDE), "white"))
        W = Image.new("RGB", (4 * SIDE + 30, SIDE), "white"); [W.paste(x, (n * (SIDE + 10), 0)) for n, x in enumerate(ps)]
        f = f"{len(out) + 1:02d}.jpg"; W.save(LOOK / f, quality=88); out.append(dict(file=f, name=r["name"], ed=r["ed"], pixel=r["pixel"], click=r["click"], match=e, weak=weak)); print(f, r["name"], r["ed"], "click", [round(x) for x in r["click"]], "match", e and [round(x) for x in e], "weak" if weak else "", "apart", e and round(size(np.subtract(e, r["click"]))))
    (LOOK / "look.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))

def relief(which):
    """The numbered far points on the height map, with real summits: for places with no usable river."""
    _, lines, box, pics = RS.load(); D = json.loads((LOOK / "look.json").read_text()); R_ = rows_(); FULL = 7000; C_ = 30.0; 
    for k in which:
        d = D[k - 1]; r = next(x for x in R_ if x["name"] == d["name"] and x["ed"] == d["ed"] and x["pixel"] == d["pixel"]); ann = ann_of(r["sheet"]); warp = B.warp(ann)
        im = Image.open(pics[r["sheet"]]).convert("RGB"); kk = im.width / ann["items"][0]["target"]["source"]["width"]; a = np.asarray(im); p = np.array(r["pixel"], float); click = np.array(r["click"])
        t = np.linspace(-1300, 1300, 11); u, v = np.meshgrid(t, t); q = p + np.stack([u.ravel(), v.ravel()], 1); ll = warp(q); g = RT.bonne(ll); o = RT.bonne(warp(p[None]))[0]
        lin = lambda z: np.c_[z / 1e4, np.ones(len(z))]; quad = lambda z: np.c_[z / 1e4, (z / 1e4) ** 2, z[:, :1] * z[:, 1:] / 1e8, np.ones(len(z))]
        back = np.linalg.lstsq(lin(g - o), q, rcond=None)[0]; geo = np.linalg.lstsq(quad(g - o), ll, rcond=None)[0]
        X, Y = np.meshgrid(-HALF_M + PX * np.arange(SIDE), HALF_M - PX * np.arange(SIDE)); w = lin(np.c_[X.ravel(), Y.ravel()]) @ back * kk
        old = Image.fromarray(np.stack([ndi.map_coordinates(a[..., c], [w[:, 1], w[:, 0]], order=1, mode="constant", cval=255).reshape(SIDE, SIDE) for c in range(3)], 2).astype(np.uint8))
        def heights(centre, half, step):
            n = int(2 * half / step) + 1; x, y = np.meshgrid(-half + step * np.arange(n), half - step * np.arange(n)); z = np.c_[x.ravel(), y.ravel()] + centre; l = quad(z) @ geo
            with rasterio.open(RC.MAIN / "dem-glo30/all.vrt") as f:
                W = from_bounds(l[:, 0].min() - .01, l[:, 1].min() - .01, l[:, 0].max() + .01, l[:, 1].max() + .01, f.transform).round_offsets().round_lengths(); e = f.read(1, window=W, boundless=True, fill_value=0).astype(np.float32); T = f.window_transform(W)
            return ndi.map_coordinates(e, [(l[:, 1] - T.f) / T.e - .5, (l[:, 0] - T.c) / T.a - .5], order=1, mode="nearest").reshape(n, n)
        Z = heights(np.zeros(2), FULL, C_); top = (Z == ndi.maximum_filter(Z, footprint=np.hypot(*np.mgrid[-15:16, -15:16]) <= 15)); ys, xs = np.where(top); sm = [(float(Z[i, j]), -FULL + C_ * j, FULL - C_ * i) for i, j in zip(ys, xs) if 15 <= i < Z.shape[0] - 15 and 15 <= j < Z.shape[1] - 15]
        def panel(centre, title):
            z = heights(centre, HALF_M, PX); z = ndi.gaussian_filter(z, 1.5); gy, gx = np.gradient(z, PX); n = np.sqrt(1 + 4 * (gx ** 2 + gy ** 2)); h = np.clip((.7 + 2 * (gx * .5 - gy * .5) * -1 * -.7) / n, 0, 1); rgb = np.stack([150 + 100 * h] * 3, 2)
            for st, col in ((25, (190, 140, 90)), (100, (120, 60, 20))):
                b = np.floor(z / st); edge = (b != np.roll(b, 1, 0)) | (b != np.roll(b, 1, 1)); rgb[edge] = col
            i = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)); dr = ImageDraw.Draw(i)
            lo, hi = o + centre - HALF_M, o + centre + HALF_M
            for m in np.where((box[:, 0] < hi[0]) & (box[:, 2] > lo[0]) & (box[:, 1] < hi[1]) & (box[:, 3] > lo[1]))[0]:
                q_ = lines[m] - o - centre; dr.line([(float((x + HALF_M) / PX), float((HALF_M - y) / PX)) for x, y in q_], fill=(0, 80, 220), width=2)
            for e, x, y in sm:
                x, y = (x - centre[0] + HALF_M) / PX, (HALF_M - y + centre[1]) / PX
                if 0 < x < SIDE and 28 < y < SIDE: dr.polygon([(x, y - 6), (x - 5, y + 4), (x + 5, y + 4)], fill="red"); dr.text((x + 7, y - 8), f"{e:.0f}", fill="red", font=small)
            c = SIDE / 2; dr.ellipse([c - 14, c - 14, c + 14, c + 14], outline=(0, 0, 0), width=3); dr.rectangle([0, 0, SIDE, 28], fill="white"); dr.text((6, 3), title, fill="black", font=font); return i
        i = old; dr = ImageDraw.Draw(i); c = SIDE / 2; dr.ellipse([c - 14, c - 14, c + 14, c + 14], outline=(0, 0, 0), width=3); dr.rectangle([0, 0, SIDE, 28], fill="white"); dr.text((6, 3), f"{k}. {d['name']} {d['ed']}: old map", fill="black", font=font)
        ps = [i, panel(np.zeros(2), "today's relief, sheet as placed"), panel(-click, f"today's relief at your click ({size(click):.0f} m)")]; W = Image.new("RGB", (3 * SIDE + 20, SIDE), "white"); [W.paste(x, (n * (SIDE + 10), 0)) for n, x in enumerate(ps)]; W.save(LOOK / f"dem{k:02d}.jpg", quality=88)
        at = lambda z: float(ndi.map_coordinates(Z, [[(FULL - z[1]) / C_], [(z[0] + FULL) / C_]], order=1)[0])
        print(k, d["name"], "click", np.round(click), "| height at place", round(at((0, 0))), "at click", round(at(-click)), "| hills match", {h: [round(x, 2) for x in m["hills"]] if m["hills"] else None for h, m in r["got"].items()})
        print("   summits (height, m from place, m from click, E, N):", [(round(e), round(np.hypot(x, y)), round(np.hypot(x + click[0], y + click[1])), round(x), round(y)) for e, x, y in sorted(sm, key=lambda s: np.hypot(s[1], s[2]))[:14]])

def page():
    """One page of all pictures, grouped by the reading in docs/research/remeasure-16-readings.json."""
    D = json.loads((LOOK / "look.json").read_text()); X = json.loads((N.REPO / "docs/research/remeasure-16-readings.json").read_text())
    h = '<!doctype html><meta charset=utf-8><title>Far points, side by side</title><style>body{font:16px/1.4 system-ui;margin:16px;background:#fff;color:#111}img{width:100%;display:block}h2{margin:32px 0 4px}p{margin:14px 0 4px}</style>' + X["intro"]
    for g in X["groups"]:
        h += f'<h2>{g["title"]} ({len(g["rows"])})</h2>' + "".join(f'<p><b>{r["row"]}. {D[r["row"] - 1]["name"]}, {D[r["row"] - 1]["ed"]} edition</b> {r["reading"]}</p><img loading=lazy src="{r["picture"]}">' for r in g["rows"])
    (LOOK / "index.html").write_text(h); print(LOOK / "index.html")

if __name__ == "__main__":
    cmd, rest = (ARGS or ["help"])[0], ARGS[1:]
    if cmd == "match": r = match_all(int(rest[0]) if rest else None); print("points matched", len(r))
    elif cmd == "relief": relief([int(x) for x in rest])
    elif cmd in ("tune", "test", "look", "page"): globals()[cmd]()
    else: print(__doc__)
