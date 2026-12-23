"""Finder guess -> existing fine step, on the finder's test split (rule: docs/research/corner-finder-fine-step.md).
Run from the main checkout root: guess (torch venv) -> guesses.json; fetch (.venv, VMA_TILES_R2=1) -> windows; score (torch venv)."""
import json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
REPO = Path(__file__).resolve().parents[2]; T = REPO / "work/indochine-100k"; OUT = T / "corner-finder/fine-step"; OUT.mkdir(exist_ok=True)
MODE = sys.argv[1]; C4 = ("NW", "NE", "SE", "SW"); LIMIT, SPREAD = 12, 3.0; CF = T / "corner-finder"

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
    for sid, q in json.load(open(OUT / "guesses.json"))["1st"].items():
        for c, v in q.items():
            p = OUT / f"{sid}_{c}.png"
            if p.exists(): continue
            x0, y0 = origin(sid, v["guess"]); st = {}
            im = V.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + sid, x0, y0, 600, 600, 600, stats=st, max_workers=6)
            assert st.get("coverage", 0) >= 1, f"incomplete {sid} {c}"
            im.convert("RGB").save(p)
    print("windows", len(list(OUT.glob("*.png"))), "tile requests", count[0]); sys.exit()

import torch
sys.path[:0] = [str(CF), str(REPO / "scripts/indochine100k")]
import cf
man = json.load(open(CF / "manifest.json"))
if MODE == "guess":
    split = json.load(open(CF / "split.json")); seen = json.load(open(CF / "test-result.json")); out = {}
    dev = torch.device("mps"); net = cf.Net().to(dev); net.load_state_dict(torch.load(CF / "both.pt", map_location=dev))
    for e in ("2nd", "1st"):
        X, P, S, U = cf.dataset(split, man, e, "test"); pr = cf.predict(net, X, dev); er = cf.errs(pr, P, S); out[e] = {}
        for i, u in enumerate(U):
            assert seen[e]["sheets"][i]["sheet"] == u and np.allclose(er[i], seen[e]["sheets"][i]["err"], atol=1.0), "finder not reproduced"
            out[e][u] = {c: {"guess": [float(pr[i, k, 0] * S[i, 0]), float(pr[i, k, 1] * S[i, 1])], "err": float(er[i, k])} for k, c in enumerate(C4)}
    json.dump(out, open(OUT / "guesses.json", "w"), indent=1); print({e: len(v) for e, v in out.items()}, "guesses reproduce the test"); sys.exit()

assert MODE == "score"
import refine_corner_561 as F
sys.argv = [sys.argv[0], str(T / "corner-audit-325/model-v2/train-data")]
import corner_model_325 as M
G = json.load(open(OUT / "guesses.json"))
unet = M.UNet(); unet.load_state_dict(torch.load(T / "corner-audit-325/model-v2/model.pt", map_location="cpu")); unet.to(M.DEV).eval()
trained = {f.split("_")[0] for f in M.LAB}

def second(sid, c, g):
    p = F.WIN / f"{sid}_{c}.json"
    x0, y0 = json.loads(p.read_text())
    if not (63 <= g[0] - x0 < F.S - 63 and 63 <= g[1] - y0 < F.S - 63): return None, "guess at window edge"
    keep = F.stored; F.stored = lambda s: {c: g}
    try: q, why = F.refine_one(sid, c)
    finally: F.stored = keep
    return (None, why) if "none" in why else ([float(v) for v in q], why)

def first(sid, c, g):
    x0, y0 = origin(sid, g); p = OUT / f"{sid}_{c}.png"
    a = np.asarray(Image.open(p).convert("RGB")); fx, fy = c in ("NE", "SE"), c in ("SW", "SE")
    if fx: a = a[:, ::-1]
    if fy: a = a[::-1]
    x, y, sp, _ = M.predict(unet, np.ascontiguousarray(a))
    if sp > SPREAD: return None, f"spread {sp:.1f}"
    return [x0 + (599 - x if fx else x), y0 + (599 - y if fy else y)], "ok"

res = {}
for e, step in (("2nd", second), ("1st", first)):
    rows = []
    for u in G[e]:
        r = {"sheet": u, "name": man[e][u]["name"], "corners": {}, "unet_trained_on": e == "1st" and u in trained}
        for c in C4:
            g = G[e][u][c]["guess"]; q, why = step(u, c, g); t = man[e][u]["corners"][c]
            r["corners"][c] = {"guess": g, "guess_err": G[e][u][c]["err"], "fine": q, "why": why, "err": q and math.dist(q, t)}
        v = [x["err"] for x in r["corners"].values()]
        r["outcome"] = "declined" if None in v else "right" if max(v) <= LIMIT else "silently wrong"; rows.append(r)
    n = len(rows); tally = {o: sum(r["outcome"] == o for r in rows) for o in ("right", "declined", "silently wrong")}
    a = [x["err"] for r in rows for x in r["corners"].values() if x["err"] is not None]
    ok = tally["right"] >= math.ceil(.9 * n) and tally["silently wrong"] <= math.floor(.05 * n)
    res[e] = {"sheets": n, **tally, "corners_answered": len(a), "corners_right": sum(x <= LIMIT for x in a), "median_px": float(np.median(a)), "p90_px": float(np.percentile(a, 90)), "max_px": max(a), "pass": ok, "rows": rows}
    print(e, {k: v for k, v in res[e].items() if k != "rows"}, "U-Net trained on", sum(r["unet_trained_on"] for r in rows))
    for r in rows:
        if r["outcome"] != "right": print("  ", r["outcome"], r["name"], {c: (round(x["guess_err"]), x["err"] and round(x["err"], 1), x["why"]) for c, x in r["corners"].items() if x["err"] is None or x["err"] > LIMIT})
json.dump(res, open(OUT / "result.json", "w"), indent=1)
