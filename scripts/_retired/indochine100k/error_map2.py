"""Rivers and hills as error estimate and triage, both editions. Rule: docs/research/error-map-2.md.
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/error_map2.py offsets | score"""
import json, sys
from multiprocessing import get_context
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
import river_bend as BD
OUT = BD.OUT

def offsets():
    f = OUT / "offsets-1st.json"; assert not f.exists(); L, *rest = BD.RS.load(); sids = [s for e, s in BD.AA.pub if e == "1st"]
    BD.G["data"] = ({"2nd": L["1st"]}, *rest); got = {}                                          # river_bend.one reads the key "2nd"
    with get_context("fork").Pool(4) as pool:
        for n, (sid, o) in enumerate(pool.imap_unordered(BD.one, sids), 1):
            got[sid] = o
            if n % 20 == 0: print(n, "of", len(sids), flush=True)
    f.write_text(json.dumps(got)); print("squares", sum(map(len, got.values())), *(f"{w} {sum(q[w] is not None for o in got.values() for q in o)}" for w in ("rivers", "hills")))

def estimates(ed):
    got = json.loads((OUT / ("offsets.json" if ed == "2nd" else "offsets-1st.json")).read_text())
    at, v, own, kind = [], [], [], []
    for s, o in got.items():
        for q in o:
            for w in ("rivers", "hills"):
                if q[w]: at.append(q["at"]); v.append(q[w]); own.append(s); kind.append(w)
    at, v, own, kind = np.array(at), np.array(v), np.array(own), np.array(kind); T = cKDTree(at)
    sup = np.array([(np.hypot(*(v[n] - v[i]).T) <= 500).sum() - 1 >= 2 for i, n in enumerate(T.query_ball_point(at, 9000))]); d = np.hypot(*v.T); out = {}
    for s in got:
        m = own == s; med = lambda k: float(np.median(d[k])) if k.sum() >= 3 else None
        r = dict(R=med(m & (kind == "rivers")), H=med(m & (kind == "hills")), S=med(m & sup), readings=int(m.sum()), supported=int((m & sup).sum()))
        r["triage"] = "person" if r["S"] is None else "cleared" if r["S"] <= 300 and r["supported"] >= .5 * r["readings"] else "flagged" if r["S"] > 600 else "person"; out[s] = r
    return out

def score():
    import error_map as E
    S = E.load(); res = {}; tri = {}
    for ed in ("2nd", "1st"):
        X = estimates(ed); K = [k for k in S if k[0] == ed]; y = np.array([S[k]["y"] for k in K]); e = np.array([S[k]["rand"] for k in K]); bad = y[e] > np.log(600)
        p0 = np.array([np.median(np.delete(y, i)) for i in range(len(K))]); base = np.median(abs(y - p0)[e]); res[ed] = dict(scored=int(e.sum()), over_600=int(bad.sum()))
        for w in "RHS":
            got = [X.get(k[1], {}).get(w) for k in K]; p = np.array([np.log(max(30., g)) if g is not None else q for g, q in zip(got, p0)])
            rho, u, g = float(spearmanr(p[e], y[e])[0]), E.auc(p[e], bad), float(1 - np.median(abs(y - p)[e]) / base)
            res[ed][w] = dict(answers=sum(a is not None and b for a, b in zip(got, e)), rank=round(rho, 2), auc=round(u, 2), gain=round(g, 2), passes=bool(rho >= .4 and u >= .75 and g >= .15))
        res[ed]["public"] = {t: sum(v["triage"] == t for v in X.values()) for t in ("cleared", "person", "flagged")}
        for k in K:
            if S[k]["rand"]: tri.setdefault(X.get(k[1], {}).get("triage", "person"), []).append((ed, E.A.pub[k], round(float(np.exp(S[k]["y"])))))
        res[ed]["triage"] = {t: [sum(a[0] == ed for a in v), sum(a[0] == ed and a[2] > 600 for a in v)] for t, v in tri.items()}
    n = {t: (len(v), sum(a[2] > 600 for a in v)) for t, v in tri.items()}; tot = sum(a for a, _ in n.values()); c, f = n.get("cleared", (0, 0)), n.get("flagged", (0, 0))
    res["pooled"] = {k: list(v) for k, v in n.items()}
    res["marks"] = dict(half_cleared=c[0] >= .5 * tot, cleared_safe=c[0] > 0 and c[1] <= .02 * c[0], flagged_right=f[0] > 0 and f[1] >= .5 * f[0])
    (BD.RC.W / "error-map-2.json").write_text(json.dumps(res, indent=1, default=lambda x: x.item())); print(json.dumps(res, indent=1, default=lambda x: x.item()))
    for t in ("cleared", "person", "flagged"): print(t, "over 600:", [a for a in tri.get(t, []) if a[2] > 600])

if __name__ == "__main__": {"offsets": offsets, "score": score}[sys.argv[1]]()
