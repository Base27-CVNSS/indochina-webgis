"""Error in mm on paper, and sheet shift against local error (plan: docs/research/paper-scale.md). Local data only.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/paper_scale.py"""
import json
from collections import Counter
from itertools import combinations
import numpy as np
import accuracy_all as A

def stats(S, N):
    """S: {group: [offsets (n, 2) per sheet]}"""
    v, w, pv, pw, dot = [], [], [], [], []
    for g, L in S.items():
        for o in L:
            s = N[g] / len(L); v += list(np.hypot(*o.T)); w += [s / len(o)] * len(o); c = list(combinations(o, 2))
            pv += [float(np.hypot(*(a - b))) for a, b in c]; dot += [float(a @ b) for a, b in c]; pw += [s / len(c)] * len(c)
    v, w, pv, pw, dot = map(np.array, (v, w, pv, pw, dot)); o = np.argsort(v); c = np.cumsum(w[o]) / w.sum()
    return np.array([100 * w[v <= t].sum() / w.sum() for t in (50.8, 100, 200, 500)] + [A.wmed(v, w), v[o][np.searchsorted(c, .9)], A.wmed(pv, pw) / 2 ** .5, 100 * (dot * pw).sum() / pw.sum() / ((v ** 2 * w).sum() / w.sum())])
K = ["within_0.5mm", "within_1mm", "within_2mm", "within_5mm", "point_median_m", "point_p90_m", "local_m", "common_share_pct"]

def main():
    res = {}
    for ed, folders in (("2nd", ("blind-561", "blind-print")), ("1st", ("harm-test-325", "blind-print", "blind-mixed"))):
        N = Counter(A.group(ed, s) for e, s in A.pub if e == ed); N.pop("not in run", 0); P = A.points(folders)
        for ver in ("as scored", "without all doubted", "no point over 600 m"):
            S = {}
            for (e, sid), ps in P.items():
                o = np.array([e for key, e in ps if key not in A.DROP.get(ver, ())], float)
                if e != ed or len(o) < 2 or A.group(ed, sid) not in N or (ver[:2] == "no" and np.hypot(*o.T).max() > 600): continue
                S.setdefault(A.group(ed, sid), []).append(o)
            rng = np.random.default_rng(561); bs = np.array([stats({g: [L[i] for i in rng.integers(0, len(L), len(L))] for g, L in S.items()}, N) for _ in range(10000)]); q = np.percentile(bs, [2.5, 97.5], 0)
            r = res[f"{ed}, {ver}"] = dict(sheets=sum(map(len, S.values())), points=sum(len(o) for L in S.values() for o in L), **{k: [round(float(x), 1) for x in t] for k, *t in zip(K, stats(S, N), *q)})
            print(ed, ver, json.dumps(r))
    (A.ROOT / "river-check/paper-scale.json").write_text(json.dumps(res, indent=1))
if __name__ == "__main__":
    z = stats({"a": [np.array([[300, 0], [300, 0.]])]}, {"a": 1}); assert z[6] == 0 and abs(z[7] - 100) < 1e-6   # a pure shift has no local error
    main()
