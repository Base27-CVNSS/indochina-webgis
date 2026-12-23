"""Error budget of the public sheets (plan: docs/research/error-budget.md). Local data only.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/error_budget.py"""
import json
from collections import Counter
from itertools import combinations
import numpy as np
import accuracy_all as A
B, RT, ROOT = A.B, A.RT, A.ROOT
FRAME2 = 12 ** 2 / np.log(2); DRAFT2 = 50.8 ** 2 / np.log(10)          # Rayleigh mean squares; drafting median = 28 m

def repeats():
    out = {}
    for f in ("first-325", "grid-test-325", "harm-test-325", "blind-mixed", "blind-print", "blind-flags", "blind-neighbours", "blind-windows", "blind-bend"):
        P = json.loads((ROOT / f / "points.json").read_text())
        for r in P["repeat_done"]:
            m = P["sheets"][r["of"][0]]["pairs"][r["of"][1]]["modern"]; n = r.get("modern")
            if n and m: out.setdefault(f, []).append(float(np.hypot(*(RT.bonne(np.array([[m[1], m[0]]])) - RT.bonne(np.array([[n[1], n[0]]])))[0])))
    return out

def total(S, N):
    v, w, dot, pw = [], [], [], []
    for g, L in S.items():
        for o in L:
            s = N[g] / len(L); v += list(np.hypot(*o.T)); w += [s / len(o)] * len(o); c = list(combinations(o, 2))
            dot += [float(a @ b) for a, b in c]; pw += [s / len(c)] * len(c)
    v, w, dot, pw = map(np.array, (v, w, dot, pw))
    return A.wmed(v, w), float((v ** 2 * w).sum() / w.sum()), float((dot * pw).sum() / pw.sum())

def main():
    R = repeats(); P1 = json.loads((ROOT / "blind-561/points.json").read_text()); R2 = json.loads((ROOT / "repeat-561/points.json").read_text())["repeats"]
    D = json.loads((ROOT / "repeat-561/draw.json").read_text())["items"]; g = lambda q: RT.bonne(np.array([[q[1], q[0]]]))[0]
    for n, it in enumerate(D):
        r = R2[str(n)]
        if r.get("cannot"): continue
        w = B.warp(A.L["2nd"]["ann"][it["sheet"]]); p1 = P1["sheets"][it["sheet"]]["pairs"][it["index"]]
        e = [RT.bonne(w(np.array([q["pixel"]], float)))[0] - g(q["modern"]) for q in (p1, r)]; R.setdefault("repeat-561", []).append(float(np.hypot(*(e[0] - e[1]))))
    for k, v in R.items(): print(k, [round(x) for x in v])
    allr = np.array([x for v in R.values() for x in v]); sub = np.array([x for k, v in R.items() if k != "first-325" for x in v])
    print("pairs", len(allr), "median", round(float(np.median(allr))), "over 500 m", int((allr > 500).sum())); res = {}
    for ed, folders in (("2nd", ("blind-561", "blind-print")), ("1st", ("harm-test-325", "blind-print", "blind-mixed"))):
        N = Counter(A.group(ed, s) for e, s in A.pub if e == ed); N.pop("not in run", 0); P = A.points(folders); S = {}
        for (e, sid), ps in P.items():
            if e == ed and len(ps) >= 2 and A.group(ed, sid) in N: S.setdefault(A.group(ed, sid), []).append(np.array([x for k, x in ps], float))
        for name, rep in (("all repeats", allr), ("without first-325", sub)):
            rng = np.random.default_rng(561)
            def shares(S, rep):
                med, ms, shift = total(S, N); p = np.median(rep) ** 2 / 2; q = np.mean(rep ** 2) / 2
                a = np.array([12 ** 2, p, 28 ** 2]) / med ** 2; b = np.array([FRAME2, shift, q, DRAFT2]) / ms
                return np.array([*a, 1 - a.sum(), *b, 1 - b.sum(), med, ms ** .5]) * np.array([100] * 9 + [1, 1])
            bs = np.array([shares({g: [L[i] for i in rng.integers(0, len(L), len(L))] for g, L in S.items()}, rng.choice(rep, len(rep))) for _ in range(5000)])
            K = ["typ frame", "typ person", "typ drafting", "typ left", "ms frame", "ms shift", "ms person", "ms drafting", "ms left", "point median m", "point rms m"]
            r = res[f"{ed}, {name}"] = {k: [round(float(x), 1) for x in t] for k, *t in zip(K, shares(S, rep), *np.percentile(bs, [2.5, 97.5], 0))}
            print(f"\n{ed}, {name}"); [print(f"  {k:15} {v}") for k, v in r.items()]
    (ROOT / "river-check/error-budget.json").write_text(json.dumps(dict(repeats=R, shares=res), indent=1))
if __name__ == "__main__": main()
