"""The survey's origin from relief, on the double sheets placed from their own print (rule: docs/research/origin-relief-double.md).

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/indochine100k python3 work/placement/score/origin_relief.py list|known|fit [ids]|score

Positions are the survey's own, without the correction. Reads saved tiles only."""
import json, math, os, sys
from multiprocessing import get_context
from pathlib import Path
import numpy as np
import terrain_pool_561 as P, grid_terrain_561 as T
from vma_place import cut, modules, store
from old_runner import route_325 as R
from vma_place.paths import REPO

DEM = Path("~/Work/Projects/vietnam-map-archive/work/indochine-100k/dem-glo30"); P.DEM_DIR = DEM
OUT = REPO / "work/placement/score/origin-relief-double.json"; HILLY, SHIFT = 700., np.array((514., -27.)); C4 = ("NW", "NE", "SE", "SW")
load = lambda m, i: store.load("1st", m, i)["answer"]


def place(i):
    """Full-scan pixel -> lon, lat on the survey's own origin, and metres per pixel."""
    q = {c: v["px"] for c, v in load("corners", i).items()}; x0, x1, y0, y1 = (1000 * v for v in load("own_print", i)["frame"]["frame_km"])
    f = R.fit([q[c] for c in C4], [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]); ll = ground(f, INV)
    return [q[c] for c in C4], ll, math.dist((x0, y1), (x1, y1)) / math.dist(q["NW"], q["NE"])


def ground(f, inv):
    def ll(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); m = np.asarray(f(np.c_[x.ravel(), y.ravel()])); a, b = inv.transform(m[:, 0], m[:, 1]); return a.reshape(x.shape), b.reshape(x.shape)
    return ll


def inverse():
    from pyproj import Transformer
    g = json.loads((REPO / "work/placement/vma_place/profiles/modules/types.json").read_text())["all"]["own_print"]["grid"]; return Transformer.from_crs(g, "+proj=longlat +ellps=clrk80ign +no_defs", always_xy=True)


INV = inverse()


def relief(i):
    q, ll, _ = place(i); u, v = np.meshgrid(np.linspace(0, 1, 160), np.linspace(0, 1, 210)); a = [np.array(c) for c in q]
    p = ((1 - u) * (1 - v))[..., None] * a[0] + (u * (1 - v))[..., None] * a[1] + (u * v)[..., None] * a[2] + ((1 - u) * v)[..., None] * a[3]
    z = P.dem_sample(*ll(p[..., 0], p[..., 1])); z = z[~np.isnan(z)]; return float(np.percentile(z, 95) - np.percentile(z, 5)) if len(z) else 0.


def hilly():
    f = REPO / "work/placement/inputs/origin-relief-sheets.json"
    if not f.exists():
        ids = [i for i in modules.sheets(modules.edition("1st"), None) if (load("own_print", i) or {}).get("gcps") and not load("own_print", i)["signals"]]
        r = {i: round(relief(i)) for i in ids}; f.write_text(json.dumps({"about": "Double sheets placed from their print, with relief of 700 m or more (p95 - p5 inside the frame). Chosen before any fit.", "placed": len(ids), "relief_m": {i: v for i, v in r.items() if v >= HILLY}}, indent=0) + "\n")
    return list(json.loads(f.read_text())["relief_m"])


def one(i):
    cut.tools(); w, h = cut.scan_size(i); q, ll, m = place(i)
    try: return T.fit_picture(i, i[:8], np.array(cut.picture(i, cut.cut(i, {"whole": ([0, 0, w, h], w // 3)})["whole"]).convert("RGB")), q, ll, m)
    except Exception as e: return {"sheet": i, "error": f"{type(e).__name__}: {e}"[:200]}


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "list": print(len(hilly()), "hilly")
    elif what == "fit":
        got = {r["sheet"]: r for r in json.loads(OUT.read_text()) if "error" not in r} if OUT.exists() else {}; todo = [i for i in hilly() if i not in got and (not rest or any(i.startswith(x) for x in rest))]
        with get_context("spawn").Pool(int(os.environ.get("JOBS", 2))) as pool:
            for r in pool.imap_unordered(one, todo): got[r["sheet"]] = r; OUT.write_text(json.dumps(list(got.values()), indent=1)); print(len(got), r["sheet"][:8], r.get("error") or "", flush=True)
    elif what == "score":
        rng = np.random.default_rng(20261220); rows = json.loads(OUT.read_text()); assert {r["sheet"] for r in rows} == set(hilly()), "not all fitted"
        xy = lambda R_: np.array([(r["east_m"], r["north_m"]) for r in R_ if r.get("accepted")])
        new = xy(rows); old = xy([r for k in (0, 1) for r in json.loads((REPO / f"work/indochine-100k/terrain-grid-561.part{k}.json").read_text())]); far = lambda v: np.hypot(*(v - SHIFT).T)
        m = np.median(new, 0); b = np.array([np.median(new[rng.integers(0, len(new), len(new))], 0) for _ in range(5000)]); lo, hi = np.percentile(b, [2.5, 97.5], 0); d = float(np.hypot(*(m - SHIFT)))
        worst = max(float(np.hypot(*(np.array((x, y)) - SHIFT))) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])); A = "PASS" if len(new) >= 30 and d <= 100 and worst <= 150 else "KILL" if d > 200 else "UNCLEAR"
        print(f"A {A}: {len(new)} of {len(rows)} accepted, {sum('error' in r for r in rows)} errors; median {m.round().tolist()} (E {lo[0]:.0f} to {hi[0]:.0f}, N {lo[1]:.0f} to {hi[1]:.0f}), {d:.0f} m from the correction, interval's far corner {worst:.0f} m; sheets over 250 m from it {int((far(new) > 250).sum())}; old set {len(old)}, median {np.median(old, 0).round().tolist()}")
        draw = lambda v, n: np.array([np.median(v[rng.choice(len(v), n, replace=False)], 0) for _ in range(4000)]); B = {}
        for n in (1, 5, 10, 20, 40):
            t = float(np.percentile(far(draw(old, n)), 95)); s = draw(new, n); a = rng.uniform(0, 2 * np.pi, len(s)); u = np.c_[np.cos(a), np.sin(a)]; B[n] = {k: round(100 * float((far(s + k * u) > t).mean()), 1) for k in (0, 50, 100, 200, 300, 500)}; print(f"B n {n:2}  T {t:4.0f} m  alarms, %: {B[n]}")
        print("B", "PASS" if B[20][0] <= 10 and B[20][200] >= 95 else "KILL" if B[20][500] < 95 else "UNCLEAR")
