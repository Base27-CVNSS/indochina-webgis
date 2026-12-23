"""Blind click test of sheets without a ground survey (rule: docs/research/blind-test-survey.md). Page and clicks are blind_harm_325's, set-up blind_targeted's.
  VMA_MAIN=... PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/blind_survey.py draw | estimate
  ... VMA_TILES_R2=1 ... fetch   (half-size pictures, tiles host only)
  ... serve                      (http://127.0.0.1:8841)
  ... score                      (once, when the sitting is over)"""
import json, random, sys
import numpy as np
import blind_targeted as T
from vma_place import store

A, M, B = T.A, T.M, T.B; T.W = M.W = M.ROOT / "blind-survey"; M.SEED, M.PORT, M.EVERY, M.REPEATS = "survey1", 8841, 6, 5
B.DEM = M.REPO.parent / "vietnam-map-archive/work/indochine-100k/dem-glo30"         # kept once, in the main checkout
W, NO, YES, CONTROLS, SPARES = T.W, "2nd no ground survey", "2nd ground survey", 11, 3

def rivers():
    """Median of a sheet's supported river readings, m (two others of either kind within 9 km and 500 m; 3 at least)."""
    out = {}
    for s, L in json.loads((M.ROOT / "river-check/bend/offsets.json").read_text()).items():
        r = [(w["at"], w[k], k) for w in L for k in ("rivers", "hills") if w.get(k)]
        if len(r) < 3: continue
        at, o = (np.array([x[i] for x in r], float) for i in (0, 1)); near = lambda a, d: np.hypot(*(a[:, None] - a[None]).transpose(2, 0, 1)) < d
        n = (near(at, 9000) & near(o, 500)).sum(1) - 1; k = [i for i in range(len(r)) if n[i] >= 2 and r[i][2] == "rivers"]
        if len(k) >= 3: out[s] = round(float(np.hypot(*np.median(o[k], 0))))
    return out

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    seen = {i: r["edge"] for i, r in json.loads((M.REPO / "work/placement/inputs/edge-checked.json").read_text())["sheets"].items()}
    single = lambda s: seen.get(s, store.load("2nd", "type", s)["answer"]["type"]) == "single"
    shown = {s for f in (*T.SHOWN, "blind-targeted") for s in json.loads((M.ROOT / f / "points.json").read_text())["sheets"]}; used = M.clicked(); r = rivers()
    pool = {g: sorted(s for e, s in A.pub if e == "2nd" and single(s) and A.lab[s]["survey"] == g[4:] and s not in shown) for g in (NO, YES)}
    c = random.Random("survey1:controls").sample([s for s in pool[YES] if s not in used], CONTROLS + SPARES)
    take = {NO: pool[NO], YES: c[:CONTROLS]}; order = [s for v in take.values() for s in v]; random.Random("survey1:order").shuffle(order)
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!points.json\n!score.json\n!.gitignore\n"); ids = order + c[CONTROLS:]
    out.write_text(json.dumps(dict(seed="survey1", groups=take, reserve_by={NO: [], YES: c[CONTROLS:]}, reserve=c[CONTROLS:], order=order, names={s: A.pub["2nd", s] for s in ids},
                                   clicked_before=[s for s in ids if s in used], rivers_m={s: r.get(s) for s in ids}), indent=1, ensure_ascii=False))
    print({g: len(v) for g, v in take.items()}, "clicked before for another purpose", sum(s in used for s in ids), "rivers answer", sum(s in r for s in ids))

def score():
    from scipy.stats import mannwhitneyu
    out = W / "score.json"; assert not out.exists(), "scored once"
    d, ann, _ = T.setup(); P = json.loads((W / "points.json").read_text()); g = T.member(d); assert all(P["sheets"].get(s, {}).get("done") for s in T.queue(P)), "the sitting is not over"
    rows = [dict(sheet=s, name=d["names"][s], group=g[s], each=[round(float(x)) for x in T.misses(ann[s], v["pairs"])], miss=round(float(np.median(T.misses(ann[s], v["pairs"]))), 1), rivers=d["rivers_m"][s]) for s, v in P["sheets"].items() if len(v["pairs"]) >= 2]
    left = [s for s, v in P["sheets"].items() if len(v["pairs"]) < 2]; rep = []
    for r in P["repeat_done"]:
        a = P["sheets"][r["of"][0]]["pairs"][r["of"][1]]["modern"]; rep.append(round(float(B.metres(np.array([[a[1], a[0]]]), *r["modern"])[0])))
    def test(skip=()):
        a, b = ([r["miss"] for r in rows if r["group"] == k and r["sheet"] not in skip] for k in (NO, YES)); return dict(n=[len(a), len(b)], medians_m=[round(float(np.median(v))) if v else None for v in (a, b)], p=round(float(mannwhitneyu(a, b, alternative="greater").pvalue), 4) if a and b else None)
    t = test(); (n, m), (x, y) = t["n"], t["medians_m"]; void = sum(v > 500 for v in rep) > 1
    verdict = "no verdict" if void or n < 22 or m < 8 else "pass" if t["p"] < .05 and x - y >= 100 else "kill" if x <= y else "unclear"; k = [r for r in rows if r["rivers"] is not None]
    j = dict(verdict=verdict, test=t, by_group={q: T.summary([r for r in rows if r["group"] == q], sum(g[s] == q for s in left)) for q in (NO, YES)}, without_clicked_before=test(d["clicked_before"]), repeats_m=rep,
             rivers=dict(answered=len(k), both_over=sum(r["rivers"] > 600 and r["miss"] > 600 for r in k), rivers_only=sum(r["rivers"] > 600 >= r["miss"] for r in k), clicks_only=sum(r["rivers"] <= 600 < r["miss"] for r in k)), left=[d["names"][s] for s in left], rows=rows)
    out.write_text(json.dumps(j, indent=1, ensure_ascii=False)); print(json.dumps({a: b for a, b in j.items() if a != "rows"}, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    c = sys.argv[1]
    if c in ("draw", "score"): globals()[c]()
    elif c == "estimate": T.estimate()
    else:
        if c == "fetch":                       # IPv6 to the tile host hangs: IPv4 only
            import urllib3.util.connection as u; u.HAS_IPV6 = False
            import socket; u.allowed_gai_family = lambda: socket.AF_INET
        T.setup(); {"fetch": B.fetch, "serve": B.serve}[c]()
