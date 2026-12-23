"""Rivers and hills together as referee of each blind click (rule: docs/research/click-referee.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/click_referee.py
Run from the vma-indochine root. Local data only; no score is changed."""
import json, re
from multiprocessing import get_context
import numpy as np, rasterio
from rasterio.windows import from_bounds
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
import river_check as RC, river_sweep as RS
from terrain_fit_561 import masks

M, B, RT, CELL = RC.M, RC.B, RC.RT, RC.CELL
R = RC.R = 200; HALF = 200; CLEAR = 1.1
FOLDERS = ("blind-561", "harm-test-325", "grid-test-325", "blind-mixed", "blind-print", "blind-flags", "blind-neighbours", "blind-windows")
G = {}

def match(a, m, sub):
    if min(a.shape) < 130 or m.mean() < .5 or a[m].std() < 1e-6 or sub.std() < 1e-6: return None
    a = np.where(m, a - a[m].mean(), 0).astype(np.float32); one = np.ones_like(a); sub = sub - sub.mean()
    num = fftconvolve(sub, a[::-1, ::-1], mode="valid"); s1 = fftconvolve(sub, one, mode="valid"); s2 = fftconvolve(sub * sub, one, mode="valid")
    var = s2 - s1 * s1 / a.size
    c = np.where(var > 1e-3 * var.max(), num / (np.sqrt(np.clip(var, 1e-9, None)) * np.sqrt((a * a).sum())), 0)
    py, px = np.unravel_index(c.argmax(), c.shape); yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
    far = np.hypot(yy - py, xx - px) * CELL > 300
    if c[py, px] <= 0 or c[py, px] < CLEAR * c[far].max(): return None
    return [float((R - px) * CELL), float((py - R) * CELL)]

def hills(ann, pic, origin, shape):
    """The sheet's brown minus blue lines on the ground grid, and the height map's ridges minus valleys with a margin."""
    item = ann["items"][0]; warp = B.warp(ann); full = item["target"]["source"]["width"]; x0, y1 = origin; ny, nx = shape
    poly = np.array([p.split(",") for p in re.search(r'points="([^"]+)"', item["target"]["selector"]["value"]).group(1).split()], float)
    lo, hi = poly.min(0), poly.max(0); u, v = np.meshgrid(np.linspace(lo[0], hi[0], 12), np.linspace(lo[1], hi[1], 12))
    px = np.stack([u.ravel(), v.ravel()], 1); ll = warp(px); xy = RT.bonne(ll); mid, sc = xy.mean(0), 2e4
    T = RC.terms((xy - mid) / sc); back = np.linalg.lstsq(T, px, rcond=None)[0]; geo = np.linalg.lstsq(T, ll, rcond=None)[0]
    im = Image.open(pic).convert("RGB"); im = im.reduce(max(1, round(3 * im.width / full))); k = im.width / full
    brown, blue = masks(np.asarray(im)); f = ndi.gaussian_filter(brown.astype(np.float32) - blue, 1)
    gx, gy = np.meshgrid(x0 + CELL * np.arange(nx), y1 - CELL * np.arange(ny)); q = RC.terms((np.stack([gx.ravel(), gy.ravel()], 1) - mid) / sc) @ back
    f = ndi.gaussian_filter(ndi.map_coordinates(f, [q[:, 1] * k, q[:, 0] * k], order=1, mode="nearest").reshape(ny, nx), 50 / CELL)
    gx, gy = np.meshgrid(x0 + CELL * np.arange(-R, nx + R), y1 - CELL * np.arange(-R, ny + R))
    g = np.stack([gx.ravel(), gy.ravel()], 1); l = RC.terms((g - mid) / sc) @ geo
    assert np.abs(RT.bonne(l[::5003]) - g[::5003]).max() < 15, "inverse projection poor"
    with rasterio.open(RC.MAIN / "dem-glo30/all.vrt") as d:
        w = from_bounds(l[:, 0].min() - .01, l[:, 1].min() - .01, l[:, 0].max() + .01, l[:, 1].max() + .01, d.transform).round_offsets().round_lengths()
        z = d.read(1, window=w, boundless=True, fill_value=0).astype(np.float32); t = d.window_transform(w)
    z = np.where(z < -100, 0, z); c, r = (l[:, 0] - t.c) / t.a - .5, (l[:, 1] - t.f) / t.e - .5
    z = ndi.map_coordinates(z, [r, c], order=1, mode="nearest").reshape(gx.shape)
    return f, ndi.gaussian_filter(z, 100 / CELL) - ndi.gaussian_filter(z, 300 / CELL)

def one(job):
    ed, sid = job; L, lines, box, pics, pts, names = G["data"]; ann = L[ed]["ann"][sid]
    blue, inside, origin = RC.on_ground(ann, pics[sid]); x0, y1 = origin; ny, nx = blue.shape
    fine = np.where(inside, np.clip(blue - ndi.gaussian_filter(blue, 2), 0, None), 0).astype(np.float32)
    ref = RC.draw_lines(lines, box, origin, blue.shape); ref = ndi.gaussian_filter(ref, 4)
    f, dog = hills(ann, pics[sid], origin, blue.shape); rows = []
    for p in pts[(ed, sid)]:
        ours = RT.bonne(B.warp(ann)(np.array([p["pixel"]], float)))[0]; now = RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]
        cx, cy = int((ours[0] - x0) / CELL), int((y1 - ours[1]) / CELL)
        ys, xs = slice(max(0, cy - HALF), min(ny, cy + HALF)), slice(max(0, cx - HALF), min(nx, cx + HALF))
        S = (slice(ys.start, ys.stop + 2 * R), slice(xs.start, xs.stop + 2 * R)); m = inside[ys, xs]
        wet = (fine[ys, xs] > .03).sum() >= 300 and (ref[S] > .02).sum() >= 1500
        rows.append(dict(ed=ed, sheet=sid, name=names[(ed, sid)], click=[round(float(v)) for v in ours - now],
                         rivers=match(fine[ys, xs], m, ref[S]) if wet else None, hills=match(f[ys, xs], m, dog[S])))
    return rows

size = lambda v: float(np.hypot(*v))
def answer(r):
    a, b = r["rivers"], r["hills"]
    return None if a is None or b is None or size(np.subtract(a, b)) > 400 else np.add(a, b) / 2
def verdict(r, click):
    e = answer(r)
    if e is None: return None
    d = size(np.subtract(e, click)); return "right" if d <= 400 else "wrong" if d > 600 else "between"

def main():
    out = RC.W / "referee.json"; assert not out.exists(), "scored once"
    L, lines, box, pics = RS.load(); pts, names = {}, {}
    for ed in ("1st", "2nd"):
        live = {r["id"]: r["name"] for r in L[ed]["rows"] if r["status"] == "public"}
        for f in FOLDERS:
            for sid, v in json.loads((M.ROOT / f / "points.json").read_text())["sheets"].items():
                if sid in live and sid in pics and v["pairs"]: pts.setdefault((ed, sid), []).extend(v["pairs"]); names[(ed, sid)] = live[sid]
    G["data"] = L, lines, box, pics, pts, names; rows = []
    with get_context("fork").Pool(4) as pool:
        for n, r in enumerate(pool.imap_unordered(one, sorted(pts)), 1):
            rows += r
            if n % 40 == 0: print(n, "of", len(pts), flush=True)
    rows.sort(key=lambda r: (r["ed"], r["name"])); far = [r for r in rows if size(r["click"]) > 600]; good = [r for r in rows if size(r["click"]) <= 300]
    rng = np.random.default_rng(15); count = lambda x, c: {k: sum(verdict(r, v) == k for r, v in zip(x, c)) for k in ("right", "wrong", "between", None)}
    plain = count(good, [r["click"] for r in good]); plant = count(good, [far[i]["click"] for i in rng.integers(len(far), size=len(good))])
    spoke = len(good) - plain[None]; real = {ed: count([r for r in far if r["ed"] == ed], [r["click"] for r in far if r["ed"] == ed]) for ed in ("1st", "2nd")}
    alone = {w: dict(good=len(good), answers=sum(r[w] is not None for r in good), over_600_from_click=sum(r[w] is not None and size(np.subtract(r[w], r["click"])) > 600 for r in good)) for w in ("rivers", "hills")}
    marks = dict(A=spoke >= .4 * len(good), B=spoke > 0 and plain["wrong"] <= .02 * spoke, C=spoke > 0 and plant["wrong"] >= .95 * spoke and plant["right"] == 0)
    res = dict(clicks=len(rows), good=len(good), far=len(far), good_verdicts=plain, planted_verdicts=plant, far_verdicts=real, alone=alone, marks=marks, verdict="pass" if all(marks.values()) else "fail")
    fix = lambda o: {str(k): fix(v) for k, v in o.items()} if isinstance(o, dict) else o
    out.write_text(json.dumps(dict(result=fix(res), rows=rows), indent=1, ensure_ascii=False, default=lambda x: x.item())); print(json.dumps(fix(res), indent=1, default=lambda x: x.item()))
    for r in far: print(r["ed"], r["name"], "click", r["click"], "rivers", r["rivers"], "hills", r["hills"], "->", verdict(r, r["click"]))

if __name__ == "__main__": main()
