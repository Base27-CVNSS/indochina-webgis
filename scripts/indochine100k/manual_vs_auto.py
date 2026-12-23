"""Each blind point of the operator against the automatic check (rivers and relief) near it. Development: no score is changed. Local data only.
  python3 -W ignore scripts/indochine100k/manual_vs_auto.py      (environment as in blind_cleared.py)
Both offsets are (placed - ground), east and north in metres, on the positions of 15 December, on which the check was made.
Automatic answer at a point: median of the supported readings of the same sheet within 9 km, at least 2; it is firm when half of them lie within 200 m of it."""
import sys, json; sys.argv = ["x", "none"]
import numpy as np
from collections import Counter
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
import blind_cleared as C
RT, B, M, A = C.RT, C.B, C.M, C.A; name, edge, ed = C.P_.name, C.P_.edge, C.P_.ed; OUT = M.ROOT / "river-check"
FOLD = (*C.T.SHOWN, "blind-targeted", "blind-survey", "blind-cleared", "blind-spread", "blind-rest"); say, auto = {}, {}
for e in ("1st", "2nd"):
    say.update(C.triage(e)); got = json.loads((OUT / "bend" / ("offsets.json" if e == "2nd" else "offsets-1st.json")).read_text())
    R = [(q["at"], q[w], s) for s, o in got.items() for q in o for w in ("rivers", "hills") if q[w]]; at, v = np.array([r[0] for r in R]), np.array([r[1] for r in R]); own = np.array([r[2] for r in R])
    sup = np.array([(np.hypot(*(v[n] - v[i]).T) <= 500).sum() - 1 >= 2 for i, n in enumerate(cKDTree(at).query_ball_point(at, 9000))])
    for s in got: k = (own == s) & sup; auto[s] = (at[k], v[k])
rows = []
for f in FOLD:
    for s, x in json.loads((M.ROOT / f / "points.json").read_text())["sheets"].items():
        if s not in edge or s not in auto or s not in A.L[ed[s]]["ann"]: continue
        w = B.warp(A.L[ed[s]]["ann"][s])
        for p in x["pairs"]:
            o = RT.bonne(w(np.array([p["pixel"]], float)))[0]; e = o - RT.bonne(np.array([[p["modern"][1], p["modern"][0]]], float))[0]; a, v = auto[s]
            n = np.hypot(*(a - o).T) <= 9000 if len(a) else np.zeros(0, bool); m = np.median(v[n], 0) if n.sum() >= 2 else None
            rows.append(dict(sheet=s, name=name[s], edge=edge[s], edition=ed[s], fold=f, slot=p.get("slot"), check=say.get(s, "no reading"), manual=[round(float(t)) for t in e], manual_m=round(float(np.hypot(*e))),
                auto=None if m is None else [round(float(t)) for t in m], auto_m=None if m is None else round(float(np.hypot(*m))), readings=int(n.sum()), firm=bool(m is not None and (np.hypot(*(v[n] - m).T) <= 200).mean() >= .5), apart=None if m is None else round(float(np.hypot(*(e - m))))))
K = [r for r in rows if r["auto"]]; F = [r for r in K if r["firm"]]; near = lambda x: x <= 600
print("points", len(rows), "sheets", len({r["sheet"] for r in rows}), "| automatic answer", len(K), "firm", len(F)); rng = np.random.default_rng(1)
for t, S in (("all", K), ("firm", F), ("firm, manual <= 600", [r for r in F if near(r["manual_m"])]), ("firm, manual > 600", [r for r in F if not near(r["manual_m"])])):
    a, m = np.array([r["auto"] for r in S], float), np.array([r["manual"] for r in S], float); d = np.hypot(*(a - m).T); sh = np.hypot(*(a[rng.permutation(len(a))] - m).T)
    print(f"{t}: n {len(S)} | apart median {np.median(d):.0f}, within 300 m {100 * (d <= 300).mean():.0f}%, 600 m {100 * (d <= 600).mean():.0f}% | shuffled {np.median(sh):.0f}, {100 * (sh <= 300).mean():.0f}% | rank {spearmanr(np.hypot(*a.T), np.hypot(*m.T))[0]:.2f}")
print("firm points, manual far x auto far:", Counter((not near(r["manual_m"]), not near(r["auto_m"])) for r in F))
G = {}
for r in rows: G.setdefault(r["sheet"], []).append(r)
def verdict(r):
    if not r["firm"]: return "check silent"
    return "check agrees" if r["apart"] <= 600 else "check disagrees"
far = {s: q for s, q in G.items() if len(q) >= 2 and np.median([r["manual_m"] for r in q]) > 600}; tab = []
for s, q in far.items():
    c = Counter(verdict(r) for r in q if r["manual_m"] > 600); keep = [r["manual_m"] for r in q if not (r["manual_m"] > 600 and verdict(r) == "check disagrees")]
    tab.append((name[s], edge[s], ed[s], say.get(s, "no reading"), round(float(np.median([r["manual_m"] for r in q]))), [(r["manual_m"], r["auto_m"] if r["firm"] else None, r["apart"] if r["firm"] else None) for r in q], dict(c)))
kind = Counter("only doubted" if set(t[6]) == {"check disagrees"} else "supported" if t[6].get("check agrees") and not t[6].get("check disagrees") else "silent" if set(t[6]) == {"check silent"} else "mixed" for t in tab)
print("sheets over 600 m (positions of 15 Dec):", len(tab), kind)
for t in sorted(tab, key=lambda t: -t[4]): print(*t, sep=" | ")
(OUT / "manual-vs-auto.json").write_text(json.dumps(rows, indent=0, ensure_ascii=False))
