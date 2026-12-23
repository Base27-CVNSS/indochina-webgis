"""The ground witness of print_ground.py on the wrong cells its candidates name (rule: docs/research/print-ground-2026-12-23.md): same readings, same support rule, one sheet replaced at a time, computed without redoing the whole edition.
Run from the root: PYTHONPATH as print_ground.py. Writes print-ground/wrong-cells.json."""
import json
import numpy as np
from scipy.spatial import cKDTree
import automeasure as AM, print_ground as G
C = G.rd(G.OUT / "candidates.json"); got = G.base_readings(); ed = G.editions(C); P = {}
for e in ("1st", "2nd"):
    R = [(q["at"], q[w], s) for s, o in got.items() if ed[s] == e for q in o for w in ("rivers", "hills") if q[w]]; P[e] = (np.array([r[0] for r in R]), np.array([r[1] for r in R]), np.array([r[2] for r in R])); P[e] += (cKDTree(P[e][0]),)
def ask(s, r):
    at, v, own, T = P[ed[s]]; X = [(q["at"], q[w]) for q in r for w in ("rivers", "hills") if q[w]]
    if not X: return False, None, 0, 0
    a, u = (np.array([x[k] for x in X], float) for k in (0, 1)); mine = cKDTree(a); sup = []
    for i in range(len(a)):
        n = [j for j in T.query_ball_point(a[i], 9000) if own[j] != s]; m = [j for j in mine.query_ball_point(a[i], 9000) if j != i]
        sup.append((np.hypot(*(v[n] - u[i]).T) <= 500).sum() + (np.hypot(*(u[m] - u[i]).T) <= 500).sum() >= 2)
    sup = np.array(sup); ok = bool(sup.sum() >= 3 and sup.sum() >= .5 * len(sup)); return ok, float(np.median(np.hypot(*u[sup].T))) if sup.any() else None, int(sup.sum()), len(sup)
right = {s: ask(s, got[s]) for s in got}; base = G.rd(G.AMD / "score.json")["base"]; same = sum(right[s][0] == base[s]["measured"] for s in right if s in base); print("same answer as the measure on", same, "of", sum(s in base for s in right), "sheets in place")
W = [(s, x["k"], x["from_published_m"], *ask(s, G.rd(p))) for s, e in C.items() for x in e["candidates"] if not x["same_as_published"] and (p := G.OUT / "read" / f"{s}+c{x['k']}.json").exists()]
hit = [w for w in W if w[3] and w[4] <= 600]; n = G.rd("work/placement/inputs/sheet-names.json")["names"]
print("wrong cells read", len(W), "on", len({w[0] for w in W}), "sheets | measured there", sum(w[3] for w in W), "| confirmed within 600 m", len(hit), [(n[w[0]], round(w[2] / 1000, 1), round(w[4]), w[5], w[6]) for w in hit]); print("no reading at all", sum(w[6] == 0 for w in W), "| share of readings supported: wrong cells median", np.median([w[5] / w[6] for w in W if w[6]]).round(2), "in place", np.median([r[2] / r[3] for r in right.values() if r[3]]).round(2))
(G.OUT / "wrong-cells.json").write_text(json.dumps([dict(zip(("sheet", "k", "away_m", "measured", "error_m", "supported", "readings"), w)) for w in W], default=float))
