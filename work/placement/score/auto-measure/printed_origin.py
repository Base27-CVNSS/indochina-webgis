"""The error of each automatically measured sheet on the printed origin: the same supported readings, with the shift taken back out, and the same definition of error (median length).
A reading is map minus ground on the shifted positions, so on the printed origin it is the reading MINUS the shift. Support does not change, since every reading moves alike.
Writes printed-origin.json. Run from the repo root: PYTHONPATH=work/placement/score/auto-measure python3 work/placement/score/auto-measure/printed_origin.py"""
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import automeasure as AM
S = AM.OUT; SHIFT = np.array([514.0, -27.0]); ed = AM.editions(); got = AM.load(S / "read")
extra = json.loads((S / "measure5.json").read_text()); auto = json.loads((S / "stats.json").read_text())["auto"]; out = {}
for f in (S / "readings-5").glob("*.read.json"):
    got[f.name[:36]] = json.loads(f.read_text()); ed.setdefault(f.name[:36], extra[f.name[:36]].get("edition") or "1st")
for e in ("1st", "2nd"):
    R = [(q["at"], q[w], s) for s, o in got.items() if ed[s] == e for q in o for w in ("rivers", "hills") if q[w]]
    at, v, own = np.array([r[0] for r in R]), np.array([r[1] for r in R]), np.array([r[2] for r in R])
    sup = np.array([(np.hypot(*(v[n] - v[i]).T) <= 500).sum() - 1 >= 2 for i, n in enumerate(cKDTree(at).query_ball_point(at, 9000))])
    for s in sorted(set(own)):
        if s in auto: k = v[(own == s) & sup]; out[s] = dict(after=float(np.median(np.hypot(*k.T))), before=float(np.median(np.hypot(*(k - SHIFT).T))), offset=[float(x) for x in np.median(k - SHIFT, 0)])
assert set(out) == set(auto); d = [abs(out[s]["after"] - auto[s]) for s in auto]
b = np.array([out[s]["before"] for s in auto]); w = np.array([out[s]["offset"] for s in auto])
print("after, against the published error: differs by over 1 m on", sum(x > 1 for x in d), "| before: median", round(np.median(b)), "5-95%", np.percentile(b, [5, 95]).round(), "<=625:", int((b <= 625).sum()), "| offset", np.median(w, 0), "mean", w.mean(0).round(), "| closer after", sum(out[s]["after"] < out[s]["before"] for s in out))
(S / "printed-origin.json").write_text(json.dumps(out, indent=0))
