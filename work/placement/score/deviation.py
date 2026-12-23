"""How far is each placed sheet from the reference run, on the ground? By edge type; 2nd edition. Writes nothing.

    PYTHONPATH=work/placement [VMA_RESULTS=folder] python3 work/placement/score/deviation.py [another results folder, to list what changed]

The formula of scripts/placement/deviation_check.py (bar: 100 m). Reference: run 2026-12-16-corpus-o, which had hand lists; a sheet it
left to a person has a placement here only from the tick check, so it is listed, not scored."""
import json, math, sys
from pathlib import Path
import numpy as np
from vma_place import modules, store
from vma_place.paths import REPO

ref = {v["sheet"]: v["gcps"] for v in json.loads((REPO / "work/placement/runs/indochine-100k/2026-12-16-corpus-o/indochine-100k-2nd/routing.json").read_text())["placed"].values()}
ids = modules.sheets(modules.edition("2nd"), None); other = Path(sys.argv[1]) if sys.argv[1:] else None


def far(ga, gb) -> float:
    f = [np.linalg.lstsq(np.array([[*x["pixel"], 1] for x in g], float), np.array([x["lonlat"] for x in g]), rcond=None)[0] for g in (ga, gb)]
    P = np.array([[*x["pixel"], 1] for x in [*ga, *gb]], float); d = P @ f[0] - P @ f[1]; lat = math.radians(float((P @ f[0])[:, 1].mean()))
    return float(np.hypot(d[:, 0] * 111320 * math.cos(lat), d[:, 1] * 110574).max())


out = {}
for i in ids:
    a = (store.load("2nd", "second", i) or store.load("2nd", "decide", i))["answer"]; t = store.load("2nd", "type", i)["answer"]["type"]; n = out.setdefault(t, {"placed": 0, "scored": 0, "within 100 m": 0, "far": [], "not in reference": []})
    was = json.loads((other / f"2nd/decide/{i}.json").read_text())["answer"] if other else None; d = round(far(a["gcps"], ref[i])) if i in ref else None
    if was and bool(was["signals"]) != bool(a["signals"]): print(f"{t:7}{a['name']:26}{i[:8]}  was {was['signals'] or 'placed'}  now {a['signals'] or 'placed'}  {d} m from the reference; {round(far(a['gcps'], was['gcps']))} m from before")
    if a["signals"]: continue
    n["placed"] += 1
    if d is None: n["not in reference"].append(a["name"]); continue
    n["scored"] += 1; n["within 100 m"] += d <= 100
    if d > 100: n["far"].append((a["name"], d))
for t, n in out.items(): print(t, n)
