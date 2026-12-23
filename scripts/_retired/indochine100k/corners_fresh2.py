"""Step A of docs/research/fresh-run.md (version 2, development: fixes found from the step A failures; see docs/research/fresh-run.md): five-fold finder guess -> window cut around it -> the existing fine step, for all 566 sheets.
Run from the main checkout root. fetch (.venv, VMA_TILES_R2=1, cap 2,000 requests) | score (torch venv).
2nd edition: refine_corner_561.refine_one started at the guess. 1st edition: the corner U-Net (spread <= 3 px, else declined).
Writes corner-finder/fresh/corners-fresh.json; compares with the current corners (information, not a test)."""
import json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
REPO = Path(__file__).resolve().parents[2]; T = REPO / "work/indochine-100k"; CF = T / "corner-finder"; OUT = CF / os.environ.get("FRESH_DIR", "fresh"); OUT.mkdir(exist_ok=True)
MODE = sys.argv[1]; C4 = ("NW", "NE", "SE", "SW"); SPREAD = 3.0; LIMIT = 12
G = json.load(open(CF / "folds/rough-corners.json"))
ED = {"1st": sorted({r["sid"] for r in json.load(open(T / "corner-audit-325/audit.json"))}), "2nd": sorted(json.load(open(T / "corners-refined-all-561.json")))}

def origin(sid, g):
    info = json.load(open(CF / f"img/{sid}.info.json"))
    return min(max(0, round(g[0]) - 300), info["width"] - 600), min(max(0, round(g[1]) - 300), info["height"] - 600)

if MODE == "fetch":
    assert os.environ.get("VMA_TILES_R2") == "1"
    sys.path.insert(0, str(REPO / "work/core"))
    from vma_core import iiif as V
    get, count = V._vma_get, [0]
    def only_r2(u, *a, **k):
        assert u.startswith("https://tiles.maparchive.vn/"), u
        count[0] += 1; assert count[0] <= 2000, "request cap"; return get(u, *a, **k)
    V._vma_get = only_r2
    try:
        for e in ("2nd", "1st"):
            for sid in ED[e]:
                for c in C4:
                    p = OUT / f"{sid}_{c}.png"
                    if p.exists(): continue
                    x0, y0 = origin(sid, G[sid]["corners"][c]); st = {}
                    im = V.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + sid, x0, y0, 600, 600, 600, stats=st, max_workers=6)
                    if st.get("coverage", 0) < 1: print("incomplete", sid, c); continue
                    im.convert("RGB").save(p); (OUT / f"{sid}_{c}.json").write_text(json.dumps([x0, y0]))
    finally: print("windows", len(list(OUT.glob("*.png"))), "tile requests", count[0])
    sys.exit()

assert MODE == "score"
import torch
sys.path[:0] = [str(REPO / "scripts/indochine100k")]
import refine_corner_561 as F
F.WIN = OUT
sys.argv = [sys.argv[0], str(T / "corner-audit-325/model-v2/train-data")]
import corner_model_325 as M
unet = M.UNet(); unet.load_state_dict(torch.load(T / "corner-audit-325/model-v2/model.pt", map_location="cpu")); unet.to(M.DEV).eval()
trained = {f.split("_")[0] for f in M.LAB}

STARTS = [(dx, dy) for dx in (-20, 0, 20) for dy in (-20, 0, 20)]; AGREE, TOL = 6, 4.0
def second_one(sid, c, g):
    keep = F.stored; F.stored = lambda s: {c: g}
    try: q, why = F.refine_one(sid, c)
    finally: F.stored = keep
    return (None, why) if "none" in why else ([float(v) for v in q], why)

def second(sid, c, g):
    """Version 2: nine starts around the guess; answer only when at least 6 land within 4 px of their median (a corner the
    line choice flips on, such as the double border, is declined, not guessed)."""
    p = OUT / f"{sid}_{c}.json"
    if not p.exists(): return None, "no window"
    pts = [q for q, _ in (second_one(sid, c, [g[0] + dx, g[1] + dy]) for dx, dy in STARTS) if q]
    if len(pts) < AGREE: return None, f"only {len(pts)} starts found a line"
    m = np.median(np.array(pts), axis=0); near = [q for q in pts if math.dist(q, m) <= TOL]
    if len(near) < AGREE: return None, f"unstable ({len(near)} of {len(pts)} agree)"
    return [float(v) for v in np.mean(near, axis=0)], f"vote {len(near)}/9"

def first(sid, c, g):
    p = OUT / f"{sid}_{c}.png"
    if not p.exists(): return None, "no window"
    x0, y0 = json.loads((OUT / f"{sid}_{c}.json").read_text())
    a = np.asarray(Image.open(p).convert("RGB")); fx, fy = c in ("NE", "SE"), c in ("SW", "SE")
    if fx: a = a[:, ::-1]
    if fy: a = a[::-1]
    a = np.ascontiguousarray(a)
    x, y, sp, _ = M.predict(unet, a)
    if sp > SPREAD:                       # version 2: the four cuts assume the corner is near the window centre; centre them on the first answer and ask again (same 3 px rule)
        x, y, sp, _ = M.predict(unet, a, centre=(float(x), float(y)))
        if sp > SPREAD: return None, f"spread {sp:.1f} after recentring"
    return [x0 + (599 - x if fx else x), y0 + (599 - y if fy else y)], "ok"

cur2 = json.load(open(T / "corners-refined-all-561.json"))
cur1 = {}
for r in json.load(open(T / "corner-audit-325/model-v2/corners-all.json")):
    if r["ok"]: cur1.setdefault(r["sid"], {})[r["c"]] = r["new"]
res = {}
for e, step in (("2nd", second), ("1st", first)):
    rows = {}
    for sid in ED[e]:
        r = {"corners": {}, "unet_trained_on": e == "1st" and sid in trained}
        for c in C4:
            g = G[sid]["corners"][c]; q, why = step(sid, c, g)
            cur = cur2[sid][c]["px"] if e == "2nd" else cur1.get(sid, {}).get(c)
            r["corners"][c] = {"guess": g, "fine": q, "why": why, "current": cur, "diff_px": (math.dist(q, cur) if q and cur else None)}
        d = [x["diff_px"] for x in r["corners"].values()]
        r["answered_all4"] = all(x["fine"] for x in r["corners"].values())
        r["outcome"] = "declined" if not r["answered_all4"] else "no current" if None in d else "same (<=12 px)" if max(d) <= LIMIT else "differs (>12 px)"
        rows[sid] = r
    n = len(rows); tally = {}
    for r in rows.values(): tally[r["outcome"]] = tally.get(r["outcome"], 0) + 1
    diffs = [x["diff_px"] for r in rows.values() for x in r["corners"].values() if x["diff_px"] is not None]
    res[e] = {"sheets": n, "outcomes": tally, "corners_answered": sum(1 for r in rows.values() for x in r["corners"].values() if x["fine"]), "corners_total": 4 * n,
              "diff_median_px": float(np.median(diffs)), "diff_p90_px": float(np.percentile(diffs, 90)), "diff_max_px": max(diffs), "rows": rows}
    print(e, {k: v for k, v in res[e].items() if k != "rows"})
json.dump(res, open(OUT / "corners-fresh.json", "w"), indent=1)
