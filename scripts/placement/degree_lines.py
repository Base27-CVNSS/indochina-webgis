"""Place a sheet by its printed meridians and parallels (rule: docs/research/degree-lines-12.md). Saved tiles only.

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/placement python3 scripts/placement/degree_lines.py controls | left"""
import json, random, sys
import numpy as np
from pathlib import Path
from pyproj import Transformer
from scipy.optimize import least_squares
from vma_place import cut, modules, store
from vma_place.paths import REPO
from vma_place.shape import GRADE, PARIS, ellipsoid, projection

RUN = REPO / "work/placement/runs/modules-2026-12-21-f"; OUT = REPO / "work/placement/answers/degree-lines"; HALF = 2.1; STEP = .2
rd = lambda p: json.loads(Path(p).read_text()); NAME = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]
FWD = Transformer.from_crs(ellipsoid(), projection(False), always_xy=True); INV = Transformer.from_crs(projection(False), ellipsoid(), always_xy=True)
def km(lon, lat): x, y = FWD.transform(np.asarray(lon, float) * GRADE + PARIS, np.asarray(lat, float) * GRADE); return np.stack([x, y], -1) / 1000
def grades(q): q = np.asarray(q, float); a, b = INV.transform(q[..., 0] * 1000, q[..., 1] * 1000); return np.stack([(np.asarray(a) - PARIS) / GRADE, np.asarray(b) / GRADE], -1)
to_km = lambda A, p: np.asarray(p, float) @ A[:, :2].T + A[:, 2]
to_px = lambda A, q: (np.asarray(q, float) - A[:, 2]) @ np.linalg.inv(A[:, :2]).T
EDGE = {r.split("\t")[0]: r.split("\t")[3] for r in (RUN / "sheets.tsv").read_text().splitlines()[1:]}; GROUPS = [8.22, 8.46, 14.28]


def picture(i):
    cut.tools(); w, h = cut.scan_size(i); lw = round(w / HALF); im = cut.picture(i, cut.cut(i, {"m": ([0, 0, w, h], lw)})["m"]).convert("RGB")
    return np.asarray(im).min(2).astype(float), w / im.size[0]


def rough(marks, m_px=17.6, top=None):
    """marks: ('lon' or 'lat', grades, x, y) in half-size px -> shift, turn and one scale. top: NW and NE of the frame; its direction then gives the turn."""
    P = np.array([m[2:] for m in marks], float); k = np.array([m[0] == "lat" for m in marks]).astype(int); v = np.array([m[1] for m in marks], float)
    A = lambda p: np.array([[p[2] * np.cos(p[3]), p[2] * np.sin(p[3]), p[0]], [p[2] * np.sin(p[3]), -p[2] * np.cos(p[3]), p[1]]])
    c = km(v[k == 0].mean(), v[k == 1].mean()); s = m_px / 1000; o = P.mean(0)
    f = lambda p: (grades(to_km(A(p), P))[np.arange(len(P)), k] - v) * 100
    if top is not None: (x0, y0), (x1, y1) = top; turn = np.arctan2(y1 - y0, x1 - x0); f0 = f; f = lambda p: np.r_[f0(p), (p[3] - turn) * 1000]
    r = least_squares(f, [c[0] - s * o[0], c[1] + s * o[1], s, 0], x_scale=[1, 1, .001, .001]); return A(r.x), r.fun[:len(P)] * 1000


def on_edge(q, side):
    """Is this place on a side of the frame (NW, NE, SE, SW)? A meridian and the side can be 20 px apart."""
    c = np.asarray(side, float); return any(abs((b - a)[0] * (q - a)[1] - (b - a)[1] * (q - a)[0]) / np.hypot(*(b - a)) < 7 for a, b in zip(c, np.roll(c, -1, 0)))


def follow(g, A, box, reach, side=()):
    """Every 0.2-grade line inside box (half-size px): where it is seen. -> list of (kind, grades, x, y)"""
    x0, y0, x1, y1 = box; C = grades(to_km(A, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]])); out = []; H, W = g.shape
    for kind in (0, 1):
        a, b = C[:, kind].min(), C[:, kind].max(); o = C[:, 1 - kind]
        for v in np.arange(np.ceil(a / STEP), np.floor(b / STEP) + 1) * STEP:
            t = np.linspace(o.min(), o.max(), 1500); L = to_px(A, km(np.full_like(t, v), t) if kind == 0 else km(t, np.full_like(t, v)))
            L = L[(L[:, 0] > x0) & (L[:, 0] < x1) & (L[:, 1] > y0) & (L[:, 1] < y1)]
            if len(L) < 50: continue
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
            for s in np.arange(30, d[-1] - 30, 30):
                p = np.array([np.interp(s, d, L[:, 0]), np.interp(s, d, L[:, 1])]); q = np.array([np.interp(s + 25, d, L[:, 0]), np.interp(s + 25, d, L[:, 1])]); u = (q - p) / np.hypot(*(q - p)); n = np.array([-u[1], u[0]])
                off = np.arange(-reach - 4, reach + 4.01, .5); al = np.arange(-28, 28.1, 2); X = p[0] + off[:, None] * n[0] + al * u[0]; Y = p[1] + off[:, None] * n[1] + al * u[1]
                if X.min() < 1 or Y.min() < 1 or X.max() > W - 2 or Y.max() > H - 2: continue
                xi, yi = X.astype(int), Y.astype(int); fx, fy = X - xi, Y - yi
                z = g[yi, xi] * (1 - fx) * (1 - fy) + g[yi, xi + 1] * fx * (1 - fy) + g[yi + 1, xi] * (1 - fx) * fy + g[yi + 1, xi + 1] * fx * fy
                pr = np.median(z, 1); th = pr[4:-4] if 0 else pr; dark = np.minimum(np.roll(th, 6), np.roll(th, -6)) - th; dark[:6] = dark[-6:] = -9; dark[np.abs(off) > reach] = -9; j = int(dark.argmax())
                q = p + off[j] * n
                if dark[j] > 18 and not (len(side) and on_edge(q, side)): out.append((kind, round(v, 2), *q))
    return out


def fit(marks, A0, scale=.06):
    """Affine px -> km through lines: each place must lie on its line. Far places are weighted out."""
    k = np.array([m[0] for m in marks]); v = np.array([m[1] for m in marks]); P = np.array([m[2:] for m in marks]); G = grades(to_km(A0, P)); c = np.array([GRADE * 111.32 * np.cos(np.radians(G[:, 1].mean() * GRADE)), GRADE * 111])
    s = np.array([1000, 1000, 1, 1000, 1000, 1.]); f = lambda p: (grades(to_km((p / s).reshape(2, 3), P))[np.arange(len(P)), k] - v) * c[k]
    r = least_squares(f, A0.ravel() * s, loss="cauchy", f_scale=scale); return (r.x / s).reshape(2, 3), f(r.x) * 1000


def place(g, A, box, side=()):
    for reach in (25, 12, 6): seen = follow(g, A, box, reach, side); A, res = fit(seen, A)
    lines = {}
    for m, r in zip(seen, res): lines.setdefault((m[0], m[1]), []).append(abs(r))
    good = {k: v for k, v in lines.items() if len([x for x in v if x < 100]) >= 8}; keep = [m for m, r in zip(seen, res) if (m[0], m[1]) in good]; A, res = fit(keep, A); left = {}
    n = [sum(k[0] == j for k in good) for j in (0, 1)]
    for l in good:
        if n[l[0]] < 3: continue
        rest = [m for m in keep if (m[0], m[1]) != l]; B, _ = fit(rest, A); at = np.array([m[2:] for m in keep if (m[0], m[1]) == l]); G = grades(to_km(B, at))[:, l[0]]
        left["%s %.2f" % (("lon", "lat")[l[0]], l[1])] = round(float(np.median(np.abs(G - l[1]))) * GRADE * 111320 * (np.cos(np.radians(16)) if l[0] == 0 else 1))
    return A, {"lines": {"%s %.2f" % (("lon", "lat")[k[0]], k[1]): len(v) for k, v in good.items()}, "n": n, "miss_median_m": round(float(np.median(np.abs(res))), 1), "left_out_m": left}


def verdict(A, info, full):
    sx, sy = np.hypot(*A[:, 0]) / full * 1000, np.hypot(*A[:, 1]) / full * 1000; g = min(GROUPS, key=lambda q: abs(q - (sx + sy) / 2)); why = []
    if min(info["n"]) < 2: why.append("too few lines")
    if any(v > 100 for v in info["left_out_m"].values()): why.append("a line left out is missed")
    if abs(sx / sy - 1) > .01: why.append("across and down differ")
    if max(abs(sx / g - 1), abs(sy / g - 1)) > .01: why.append("scale fits no group")
    return {"m_per_px": [round(float(sx), 3), round(float(sy), 3)], "accepted": not why, "why": why}


def controls(seed=20261221, name="controls"):
    rng = random.Random(seed); got = []; out = {}; old = {i for f in OUT.glob("controls*.json") for i in rd(f)} if name != "controls" else set()
    for e in ("1st", "2nd"):
        pool = []
        for p in sorted((RUN / "results" / e / "verdict").glob("*.json")):
            v = rd(p)
            if not v["declined"] and EDGE.get(p.stem) == "double": pool.append(p.stem)
        rng.shuffle(pool); n = 0
        for i in pool:
            if i in old: continue
            cut.tools(); w, h = cut.scan_size(i)
            if any(not q.exists() for _, q in cut.tile_files(i, [0, 0, w, h], round(w / HALF))): continue
            got.append((e, i)); n += 1
            if n == 5: break
    for e, i in got:
        v = rd(RUN / "results" / e / "verdict" / f"{i}.json")["answer"]; g, full = picture(i); P = np.array([q["pixel"] for q in v["gcps"]]) / full; f = v["frame"]
        Q = np.array([[x, y] for y in (f[3], (f[2] + f[3]) / 2, f[2]) for x in (f[0], (f[0] + f[1]) / 2, f[1])]); T = np.linalg.lstsq(np.c_[P, np.ones(9)], Q, rcond=None)[0].T
        a = np.radians(rng.uniform(-.3, .3)); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); c = Q.mean(0); b = rng.uniform(0, 2 * np.pi); d = rng.uniform(0, .4); B = np.c_[R @ T[:, :2], R @ (T[:, 2] - c) + c + d * np.array([np.cos(b), np.sin(b)])]
        A, info = place(g, B, [*P.min(0), *P.max(0)], P[[0, 2, 8, 6]]); w = verdict(A, info, full); K = [0, 2, 6, 8]; off = np.hypot(*(to_km(A, P[K]) - Q[K]).T) * 1000; out[i] = {"name": NAME[i], "edition": e, **info, **w, "corners_off_m": [round(x) for x in off]}
        print(NAME[i], e, w, info["n"], "miss", info["miss_median_m"], "left out", info["left_out_m"], "corners off", [round(x) for x in off], flush=True)
    ok = sum(o["accepted"] and max(o["corners_off_m"]) <= 150 for o in out.values()); bad = sum(o["accepted"] and max(o["corners_off_m"]) > 150 for o in out.values()); print("right", ok, "accepted and wrong", bad, "of", len(out))
    OUT.mkdir(parents=True, exist_ok=True); (OUT / f"{name}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__": {"controls": controls, "controls2": lambda: controls(20261222, "controls2"), "left": lambda: __import__("degree_lines_left").main()}[sys.argv[1]]()
