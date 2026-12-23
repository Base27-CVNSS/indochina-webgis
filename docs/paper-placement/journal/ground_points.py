"""The ground error reported on all records: measured + tried without success + never shown (those estimated from the two samples drawn from never-shown sheets).
Development. Writes ground-points.json and ground-points.tsv. Environment as in scripts/indochine100k/blind_cleared.py."""
import sys, json; sys.argv = ["x", "none"]
from pathlib import Path
from collections import Counter
import numpy as np
import blind_cleared as C
H = Path(__file__).parent; FAR = 600; rng = np.random.default_rng(580); edge, name, ed = C.P_.edge, C.P_.name, C.P_.ed
said = {s: c for e in ("1st", "2nd") for s, c in C.triage(e).items()}; clear = lambda s: said.get(s) == "cleared"
FOLD = (*C.T.SHOWN, "blind-targeted", "blind-survey", "blind-cleared", "blind-spread", "blind-rest"); P, shown, inn = {}, set(), {}
for f in FOLD:
    for s, v in json.loads((C.M.ROOT / f / "points.json").read_text())["sheets"].items():
        if s in edge: shown.add(s); inn.setdefault(s, []).append(f); P.setdefault(s, []).extend(v["pairs"])
RT, B = C.RT, C.B; vec = {}
for s, p in P.items():
    if len(p) >= 2: w = B.warp(C.placed(ed[s], s)); vec[s] = RT.bonne(np.array([w(np.array([q["pixel"]], float))[0] for q in p])) - RT.bonne(np.array([[q["modern"][1], q["modern"][0]] for q in p], float))
err = {s: float(np.median(np.hypot(*v.T))) for s, v in vec.items()}; raw = {s: float(np.median(np.hypot(*(v - np.array(C.P_.MOVE)).T))) for s, v in vec.items()}
state = {s: "measured" if s in err else "tried" if s in shown else "never shown" for s in edge}
sample = {c: [s for s in err if (("blind-cleared" if c else "blind-spread") in inn[s])] for c in (True, False)}; rest = {c: [s for s in edge if state[s] == "never shown" and clear(s) == c] for c in (True, False)}
O = {}
for g in ("single", "double", "odd", "all"):
    I = [s for s in edge if g in ("all", edge[s])]; m = np.array([err[s] for s in I if s in err]); n = Counter(state[s] for s in I); r = {c: sum(g in ("all", edge[s]) for s in rest[c]) for c in rest}
    pool = {c: np.array([err[s] for s in sample[c]]) for c in rest}          # both samples whole: too few sheets to split by edge
    est = sum(r[c] * float((pool[c] > FAR).mean()) for c in r); draws, meds, near = [], [], []
    for _ in range(4000):
        p = {c: rng.beta((v > FAR).sum() + .5, (v <= FAR).sum() + .5) for c, v in pool.items()}; draws.append(sum(rng.binomial(r[c], p[c]) for c in r))
        x = np.concatenate([m, *(rng.choice(rng.choice(pool[c], len(pool[c])), r[c]) for c in r)]); meds.append(np.median(x)); near.append((x <= 300).mean())
    v = np.concatenate([m, *(pool[c] for c in r)]); w = np.concatenate([np.ones(len(m)), *(np.full(len(pool[c]), r[c] / len(pool[c])) for c in r)]); o = np.argsort(v); half = v[o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)]
    O[g] = dict(records=len(I), **n, measured_over=int((m > FAR).sum()), measured_median=round(float(np.median(m))), median_before_correction=round(float(np.median([raw[s] for s in I if s in raw]))), closer=sum(err[s] < raw[s] for s in I if s in raw), never_cleared=r[True], never_uncleared=r[False],
        never_over=round(est, 1), never_over_95=[int(q) for q in np.percentile(draws, [2.5, 97.5])], estimate_median=round(float(half)), estimate_median_95=[round(float(q)) for q in np.percentile(meds, [2.5, 97.5])], points=int(sum(len(vec[s]) for s in I if s in vec)))
allv = {g: [vec[s] for s in vec if g in ("all", edge[s])] for g in ("single", "double", "all")}
for g, Q in allv.items():
    d = np.hypot(*np.vstack(Q).T); O[g].update(point_median=round(float(np.median(d))), local=round(float(np.median([np.hypot(*(o[a] - o[b])) / 2 ** .5 for o in Q for a in range(len(o)) for b in range(a)]))), common_shift=round(100 * float(np.mean([o[a] @ o[b] for o in Q for a in range(len(o)) for b in range(a)]) / np.mean(d ** 2))))
O["by the machine's answer"] = {k: dict(records=sum(said.get(s, "no reading") == k for s in edge), measured=sum(said.get(s, "no reading") == k for s in err), over=sum(said.get(s, "no reading") == k and e > FAR for s, e in err.items())) for k in ("cleared", "person", "flagged", "no reading")}
O["samples"] = {("cleared" if c else "not cleared"): [int((np.array([err[s] for s in v]) > FAR).sum()), len(v)] for c, v in sample.items()}; O["over 600"] = sorted(((round(e), name[s], edge[s], ed[s]) for s, e in err.items() if e > FAR), reverse=True)
(H / "ground-points.json").write_text(json.dumps(O, indent=1, ensure_ascii=False)); (H / "ground-points.tsv").write_text("sheet\tname\tedition\tedge\tstate\tmachine\terror_m\terror_before_correction_m\teast_m\tnorth_m\n" + "".join(f"{s}\t{name[s]}\t{ed[s]}\t{edge[s]}\t{state[s]}\t{said.get(s, 'no reading')}\t{round(err[s]) if s in err else ''}\t{round(raw[s]) if s in raw else ''}\t{round(float(np.median(vec[s][:, 0]))) if s in vec else ''}\t{round(float(np.median(vec[s][:, 1]))) if s in vec else ''}\n" for s in sorted(edge)))
print(json.dumps({k: v for k, v in O.items() if k != "over 600"}, ensure_ascii=False).replace("}, ", "},\n"))
