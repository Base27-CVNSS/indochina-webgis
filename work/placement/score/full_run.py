"""The full run against the saved decisions and the corrected reference (docs/research/full-run-result-2026-12-21.md).

    [REF_FIXES=work/placement/inputs/reference-fixes-2026-12-21.json] PYTHONPATH=work/placement:work/placement/score TRAIN_PYTHON work/placement/score/full_run.py OUT.json RESULTS [RESULTS UNDER IT ...]

Several folders: a run on top of another. For each sheet and step the first folder that has it counts (as in score/table.py)."""
import json, math, sys
from collections import Counter
from pathlib import Path
import numpy as np
REPO = Path.cwd(); rd = lambda p: json.loads(Path(p).read_text())
NEW = [Path(a) for a in sys.argv[2:]]; REP = REPO / "work/placement/runs/recover-62-trial"; OLD = REPO / "work/placement/runs/modules-2026-12-20-a/results"
NAME = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]; EDGE = {l.split("	")[0]: l.split("	")[2] for l in (REPO / "work/placement/runs/modules-2026-12-21-a/sheets.tsv").read_text().splitlines()[1:]}
def old(ed, m, i):
    p = REP / ed / m / f"{i}.json"; return rd(p) if p.exists() else rd(OLD / ed / m / f"{i}.json")
new = lambda ed, m, i: rd(next(p for b in NEW if (p := b / ed / m / f"{i}.json").exists()))
placed = lambda r: bool(r["answer"]) and not r["declined"]
def gap(ga, gb):
    f = [np.linalg.lstsq(np.array([[*x["pixel"], 1] for x in p], float), np.array([x["lonlat"] for x in p]), rcond=None)[0] for p in (ga, gb)]
    P = np.array([[*x["pixel"], 1] for x in [*ga, *gb]], float); d = P @ f[0] - P @ f[1]; lat = math.radians(float((P @ f[0])[:, 1].mean()))
    return float(np.hypot(d[:, 0] * 111320 * math.cos(lat), d[:, 1] * 110574).max())
GOT, diff, cnt = {}, [], Counter()
for ed in ("1st", "2nd"):
    for i in sorted({p.stem for b in NEW for p in (b / ed / "verdict").glob("*.json")}):
        b = new(ed, "verdict", i); a = old(ed, "verdict", i); cnt[EDGE[i], placed(b)] += 1
        if placed(b): GOT[i] = (ed, b)
        if placed(a) != placed(b): diff.append((i[:8], NAME.get(i), ed, "placed→not" if placed(a) else "not→placed", a["declined"], b["declined"]))
        elif placed(a) and (g := gap(a["answer"]["gcps"], b["answer"]["gcps"])) > 0.5: diff.append((i[:8], NAME.get(i), ed, f"moved {g:.1f} m", "", ""))
        elif not placed(a) and a["declined"] != b["declined"]: diff.append((i[:8], NAME.get(i), ed, "reason", a["declined"], b["declined"]))
print("per edge:", dict(cnt)); print("differences:", len(diff))
for d in diff: print("  ", d)
# reference distance, as in score/recover.py
from old_runner import route_325 as R
runs = REPO / "work/placement/runs/indochine-100k/2026-12-16-corpus-o"; D = {}
for v in rd(runs / "indochine-100k-2nd/routing.json")["placed"].values():
    if v["sheet"] in GOT: D[v["sheet"]] = gap(GOT[v["sheet"]][1]["answer"]["gcps"], v["gcps"])
rows = {v["sheet"]: v for v in rd(runs / "indochine-100k-1st/routing.json")["rows"].values()}; A = R.sheets(); FIX = rd(REPO / "work/placement/inputs/reference-corner-fixes.json")["sheets"]
import os
F2 = rd(os.environ["REF_FIXES"])["sheets"] if os.environ.get("REF_FIXES") else {}          # a later check of the reference, e.g. reference-fixes-2026-12-21.json
C = lambda f: {"NW": (f[0], f[3]), "NE": (f[1], f[3]), "SE": (f[1], f[2]), "SW": (f[0], f[2])}; m = lambda f, c: tuple(1000 * v for v in C(f)[c])
for i, (ed, b) in GOT.items():
    if ed != "1st": continue
    at = {c: v["new"] for c, v in A[i]["audit"].items() if v.get("ok") and v.get("new")} | {c: v["click"] for c, v in FIX.get(i, {}).items()} | {c: v["click"] for c, v in F2.get(i, {}).items() if c != "frame_km"}; g = F2.get(i, {}).get("frame_km", {}).get("read") or (rows.get(i, {}).get("frame") or {}).get("km")
    if not g or len(at) < 2: continue
    q = {c: v["px"] for c, v in new("1st", "corners", i)["answer"].items()}; f = b["answer"]["frame"]; f = f["frame_km"] if isinstance(f, dict) else f; P = list(q.values()); k = sorted(at)
    D[i] = float(np.hypot(*(R.fit(P, [m(f, c) for c in q])(P) - R.fit([at[c] for c in k], [m(g, c) for c in k])(P)).T).max())
over = sorted(((NAME.get(i), round(v)) for i, v in D.items() if v > 100), key=lambda x: -x[1]); n = len(D)
print(f"reference: {n - len(over)} of {n} within 100 m = {100*(n-len(over))/n:.1f}%; no reference {len(GOT)-n}; over: {over}")
for e in ("single", "double", "odd"):
    ii = [i for i in D if EDGE[i] == e]; print(f"   {e}: {sum(D[i] <= 100 for i in ii)} of {len(ii)}")
json.dump({i: round(v, 1) for i, v in D.items()}, open(sys.argv[1], "w"))
