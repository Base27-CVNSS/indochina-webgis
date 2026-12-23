"""Can lineage, neighbors or rivers predict a sheet's error? Rule: docs/research/error-map.md.
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/error_map.py"""
import csv, json
import numpy as np
from scipy.stats import spearmanr, rankdata
import blind_targeted as T
A, M, B, RT, L = T.A, T.M, T.B, T.RT, T.L; R = M.ROOT
RANDOM = {"2nd": ("blind-561", "blind-print", "blind-targeted"), "1st": ("harm-test-325", "blind-print", "blind-mixed", "blind-targeted")}

def load():
    S = {}
    for f in (*T.SHOWN, "blind-targeted"):
        for s, v in json.loads((R / f / "points.json").read_text())["sheets"].items():
            for ed in ("1st", "2nd"):
                if (ed, s) not in A.pub or not v["pairs"]: continue
                px = np.array([p["pixel"] for p in v["pairs"]], float); ll = np.array([p["modern"] for p in v["pairs"]], float)
                t = RT.bonne(ll[:, ::-1]); e = RT.bonne(B.warp(L[ed]["ann"][s])(px)) - t
                d = S.setdefault((ed, s), dict(at=[], e=[], tests=set())); d["at"] += t.tolist(); d["e"] += e.tolist(); d["tests"].add(f)
    S = {k: v for k, v in S.items() if len(v["e"]) >= 2}
    for (ed, s), v in S.items():
        v["y"] = float(np.log(np.median(np.hypot(*np.array(v["e"]).T)))); v["c"] = np.median(v["at"], 0); v["rand"] = bool(v["tests"] & set(RANDOM[ed]))
    return S

def auc(x, bad):
    r = rankdata(x); n = bad.sum(); return float((r[bad].sum() - n * (n + 1) / 2) / (n * (~bad).sum())) if 0 < n < len(bad) else None

def near(S, ed, c, skip, sd, far, default):
    w = [(np.exp(-.5 * (np.hypot(*(v["c"] - c)) / sd) ** 2), v["y"]) for k, v in S.items() if k[0] == ed and k != skip and np.hypot(*(v["c"] - c)) <= far]
    return sum(a * b for a, b in w) / sum(a for a, _ in w) if w else default

def main():
    S = load(); lab = A.lab; cards = json.loads((R / "scout-cards-561.json").read_text()); import re      # keyed by sheet name
    miss = lambda s: {m for t in (cards.get(A.pub["2nd", s], {}).get("lineage_text") or []) for m in re.findall(r"HV\W{0,2}\d{3,4}|N\W{1,2}\d{2,3}", t.upper().replace(" ", ""))}
    miss_ = miss; miss = lambda s: {re.sub(r"\W", "", m) for m in miss_(s)}
    print("mission examples", [sorted(miss(s))[:3] for (e, s) in list(S) if e == "2nd"][:6])
    off = json.loads((R / "river-check/bend/offsets.json").read_text())
    riv = {s: (lambda v: float(np.log(max(30., np.median(v)))) if len(v) >= 3 else None)([np.hypot(*w["rivers"]) for w in ws if w["rivers"]]) for s, ws in off.items()}
    out = {}
    for ed, other in (("2nd", "1st"), ("1st", "2nd")):
        K = [k for k in S if k[0] == ed]; y = np.array([S[k]["y"] for k in K]); P = {}
        med = lambda i, ok: float(np.median([y[j] for j in range(len(K)) if j != i and ok(j)])) if sum(ok(j) for j in range(len(K)) if j != i) else None
        P["P0 edition"] = np.array([med(i, lambda j: True) for i in range(len(K))])
        if ed == "2nd":
            g = [lab[k[1]]["survey"] == "ground survey" for k in K]; P["P1 survey"] = np.array([med(i, lambda j: g[j] == g[i]) for i in range(len(K))])
            ms = [miss(k[1]) for k in K]; q = [med(i, lambda j: bool(ms[i] & ms[j])) for i in range(len(K))]; n2 = sum(v is not None for v in q)
            P["P2 missions"] = np.array([a if a is not None else b for a, b in zip(q, P["P1 survey"])])
        P["P3 neighbors"] = np.array([near(S, ed, S[k]["c"], k, 40e3, 100e3, P["P0 edition"][i]) for i, k in enumerate(K)])
        if ed == "2nd":
            r = [riv.get(k[1]) for k in K]; P["P4 rivers"] = np.array([a if a is not None else b for a, b in zip(r, P["P1 survey"])])
        P["P5 other edition"] = np.array([near(S, other, S[k]["c"], None, 40e3, 50e3, P["P0 edition"][i]) for i, k in enumerate(K)])
        X = np.c_[np.ones(len(K)), P["P3 neighbors"], *([P["P1 survey"], P["P4 rivers"]] if ed == "2nd" else [P["P5 other edition"]])]
        P["P6 together"] = np.array([X[i] @ np.linalg.lstsq(np.delete(X, i, 0), np.delete(y, i), rcond=None)[0] for i in range(len(K))])
        e = np.array([S[k]["rand"] for k in K]); bad = y[e] > np.log(600); base = float(np.median(abs(y - P["P0 edition"])[e])); out[ed] = {}
        print(ed, "measured", len(K), "scored on", e.sum(), "over 600", bad.sum(), *(["sheets sharing a mission", n2, "with rivers", sum(a is not None for a in r)] if ed == "2nd" else []))
        for n, p in P.items():
            rho = float(spearmanr(p[e], y[e])[0]) if np.ptp(p[e]) > 0 else 0.; u = auc(p[e], bad); f = float(np.median(abs(y - p)[e])); gain = 1 - f / base
            ok = n[:2] != "P0" and rho >= .4 and u >= .75 and gain >= .15
            out[ed][n] = dict(rank=round(rho, 2), auc=round(u, 2), typical_factor=round(float(np.exp(f)), 2), gain=round(gain, 2), passes=bool(ok)); print("  ", n, out[ed][n])
        ids = list(range(len(K))); rng = np.random.default_rng(561); bins = [(0, 15), (15, 30), (30, 60), (60, 120)]
        pts = [(i, np.array(a) / 1e3, np.array(v)) for i, k in enumerate(K) for a, v in zip(S[k]["at"], S[k]["e"]) if np.hypot(*v) <= 1500]
        I = np.array([p[0] for p in pts]); at = np.array([p[1] for p in pts]); V = np.array([p[2] for p in pts]); D = np.hypot(*(at[:, None] - at[None]).transpose(2, 0, 1)); G = V @ V.T
        def coh(w):
            W = w[I][:, None] * w[I][None] * (I[:, None] != I[None]); ms2 = (w[I] * (V ** 2).sum(1)).sum() / w[I].sum()
            return [float((W * G * (D >= a) * (D < b)).sum() / max(1e-9, (W * (D >= a) * (D < b)).sum()) / ms2) for a, b in bins]
        c = coh(np.ones(len(K))); bs = np.percentile([coh(np.bincount(rng.integers(len(K), size=len(K)), minlength=len(K)).astype(float)) for _ in range(500)], [2.5, 97.5], 0)
        n = [int(((I[:, None] < I[None]) & (D >= a) & (D < b)).sum()) for a, b in bins]
        out[ed]["same_direction"] = {f"{a}-{b} km": dict(value=round(x, 2), interval=[round(float(l), 2), round(float(h), 2)], pairs=m) for (a, b), x, l, h, m in zip(bins, c, *bs, n)}; print("  same direction", out[ed]["same_direction"])
    (R / "error-map.json").write_text(json.dumps(out, indent=1))

if __name__ == "__main__": main()
