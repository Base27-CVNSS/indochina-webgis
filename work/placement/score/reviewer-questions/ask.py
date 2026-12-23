"""Two questions a reviewer will ask. Rule: docs/research/reviewer-questions-2026-12-23.md. Saved data only; writes answer.json. Environment as final-measure/chain.py, with final-measure on the path."""
import csv, json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import binomtest
import automeasure as AM, chain as C
OUT = Path("work/placement/score/reviewer-questions"); M = C.rd(C.OUT / "measure.json"); S = M["sheets"]; SH = np.array(M["summary"]["shift"]); SO = C.rd(C.OUT / "stats.json")["south"]; K = C.rd("work/margin-sources-580/classes-ocr.json"); O = {}
drawn = lambda i: "survey" if K[i]["kind"].startswith("survey") else "none read" if K[i]["kind"] == "none read" else "later" if K[i]["dates"] == "new" else "earlier" if K[i]["dates"] in ("old", "both") else "undated"
rows = {r["sheet"]: r for r in csv.DictReader(open("docs/paper-placement/journal/ground-points.tsv"), delimiter="\t")}; rng = np.random.default_rng(0)
# A
I = [i for i in S if S[i]["measured"] and "rivers" in S[i] and "hills" in S[i] and rows[i]["error_m"]]
P, R, H = (np.array(x, float) for x in ([[rows[i]["east_m"], rows[i]["north_m"]] for i in I], [S[i]["rivers"] for i in I], [S[i]["hills"] for i in I])); L = lambda a, b: np.hypot(*(a - b).T)
D = np.array([L(P, R), L(P, H), L(R, H)]); med = np.median(D, 1)
def noise(m): a, b, c = m ** 2; return np.array([a + b - c, a + c - b, b + c - a]) / 2
rt = lambda v: np.sign(v) * np.sqrt(np.abs(v)); B = np.array([rt(noise(np.median(D[:, rng.integers(0, len(I), len(I))], 1))) for _ in range(5000)])
O["A"] = dict(sheets=len(I), pair_medians=dict(zip(("points-rivers", "points-relief", "rivers-relief"), med.round().tolist())), noise={k: [round(float(v))] + np.percentile(B[:, j], [2.5, 97.5]).round().tolist() for j, (k, v) in enumerate(zip(("points", "rivers", "relief"), rt(noise(med))))})
# B
got = {s: o for s, o in AM.load(C.OUT / "read").items() if s not in C.TWICE}; at = {s: np.array([q["at"] for q in o]) for s, o in got.items() if o}; ok = {s for s in S if S[s]["measured"]}; sup = {}
for e in ("1st", "2nd"):
    r = [(q["at"], q[w], s) for s in sorted(got) if C.ED[s] == e for q in got[s] for w in ("rivers", "hills") if q[w]]; a, v = np.array([x[0] for x in r]), np.array([x[1] for x in r])
    for i, n in enumerate(cKDTree(a).query_ball_point(a, 9000)):
        if (np.hypot(*(v[n] - v[i]).T) <= 500).sum() >= 3: sup.setdefault(r[i][2], []).append((a[i], v[i] + SH))
near = lambda s, t: cKDTree(at[t]).query(at[s])[0] <= 3500; first = [s for s in ok if C.ED[s] == "1st"]; pairs = []
for s in sorted(ok):
    if C.ED[s] != "2nd": continue
    f = max(first, key=lambda t: near(s, t).sum())
    if near(s, f).mean() < .5 or drawn(f) in ("earlier", "later", "undated"): continue
    e = []
    for x, y in ((s, f), (f, s)):
        z = np.array([v for a, v in sup[x] if cKDTree(at[y]).query(a)[0] <= 3500]); e.append(float(np.median(np.hypot(*z.T))) if len(z) >= 3 else None)
    if None not in e: pairs.append(dict(second=rows[s]["name"], first=rows[f]["name"], second_id=s, first_id=f, group=drawn(s), first_note=drawn(f), south=bool(SO[s]), edge=C.EDGE[s], e2=round(e[0]), e1=round(e[1])))
def tab(q): d = [p["e2"] - p["e1"] for p in q]; n = len(q); w = sum(x > 0 for x in d); return dict(pairs=n, first_sheets=len({p["first_id"] for p in q}), second_worse=w, p=float(binomtest(w, n, .5, alternative="greater").pvalue), median_second=float(np.median([p["e2"] for p in q])), median_first=float(np.median([p["e1"] for p in q])), over600_second=sum(p["e2"] > 600 for p in q), over600_first=sum(p["e1"] > 600 for p in q), median_difference=float(np.median(d))) if n else dict(pairs=0)
O["B"] = {f"{'south' if so else 'elsewhere'}, {g}": tab([p for p in pairs if p["south"] == so and p["group"] == g]) for so in (True, False) for g in ("earlier", "later", "survey")}
O["B, south, earlier, first edition's note read"] = tab([p for p in pairs if p["south"] and p["group"] == "earlier" and p["first_note"] == "survey"]); O["pairs"] = pairs
# after the result (not in the rule): why the southern group has no pair
fst = [t for t in at if C.ED[t] == "1st"]; ph = [s for s in S if SO[s] and drawn(s) == "earlier"]; twin = {s: max(fst, key=lambda t: near(s, t).sum()) for s in ph}; twin = {s: f for s, f in twin.items() if near(s, f).mean() >= .5}
O["south, earlier, ground"] = dict(sheets=len(ph), no_first_edition=len(ph) - len(twin), four=[dict(second=rows[s]["name"], first=rows[f]["name"], points=[rows[s]["error_m"], rows[f]["error_m"]], automatic=[S[s].get("error_m"), S[f].get("error_m")]) for s, f in twin.items()])
(OUT / "answer.json").write_text(json.dumps(O, indent=1, ensure_ascii=False)); print(json.dumps({k: v for k, v in O.items() if k != "pairs"}, indent=0)); [print(p["second"], "|", p["first"], p["first_note"], p["e2"], p["e1"]) for p in pairs if p["south"] and p["group"] == "earlier"]
