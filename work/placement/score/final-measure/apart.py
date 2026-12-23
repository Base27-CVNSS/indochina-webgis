"""Rivers and relief apart, from the one final reading: the shift each gives alone, and the sheets each puts far from the ground, by how the sheet was drawn. Writes apart.json.
A sheet counts for a kind if at least three of its supported readings are of that kind. Environment as chain.py."""
import json
import numpy as np
import automeasure as AM, chain as C
S = C.supported({s: o for s, o in AM.load(C.OUT / "read").items() if s not in C.TWICE}); M = C.rd(C.OUT / "measure.json"); shift = np.array(M["summary"]["shift"]); SO = C.rd(C.OUT / "stats.json")["south"]
K = C.rd("work/margin-sources-580/classes-ocr.json"); drawn = lambda i: "survey" if K[i]["kind"].startswith("survey") else "none" if K[i]["kind"] == "none read" else "later" if K[i]["dates"] == "new" else "earlier"; O = {"offsets": {}}
for k in ("rivers", "hills"):
    X = {s: v[kd == k] for s, (v, kd, n) in S.items() if C.ok((v, kd, n)) and (kd == k).sum() >= 3}; O[k] = dict(sheets=len(X), shift=(-np.median([x.mean(0) for x in X.values()], 0)).round().tolist())
    e = {s: float(np.median(np.hypot(*(x + shift).T))) for s, x in X.items()}; O[k]["median_error"] = float(np.median(list(e.values()))); O["offsets"][k] = {s: x.mean(0).round().tolist() for s, x in X.items()}
    O[k]["over 600, single edge"] = {f"{a}, {d}": [sum(e[s] > 600 for s in I), len(I)] for a, so in (("south", True), ("elsewhere", False)) for d in ("earlier", "later", "survey") if (I := [s for s in e if C.EDGE[s] == "single" and SO[s] == so and drawn(s) == d])}
    O[k]["over 600, all"] = sum(v > 600 for v in e.values())
(C.OUT / "apart.json").write_text(json.dumps(O, indent=1)); print(json.dumps({k: O[k] for k in ("rivers", "hills")}, indent=0))
