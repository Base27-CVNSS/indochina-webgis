"""Error on the ground by how a sheet was drawn, as its margin says (Section 5.3.4, Tables S18 and S19), and which hand-measured sheets are settled (Section 5.3.3).
Drawn from photographs: the note names a sketch or a mosaic from air photographs, or photographs alone. Ground survey: the note names a survey, also where it was revised from photographs later;
the years in such a note can be those of the field work, so they do not date the photographs. Settled: the points of a sheet lie within 600 m of each other. That rule was made after the errors were seen.
Environment as in region.py; run ground_points.py's inputs first. Writes sources.json."""
import contextlib, io, json, math, sys; sys.argv = ["x", "none"]
from pathlib import Path
import numpy as np
from scipy.stats import fisher_exact
H = Path(__file__).parent; ROOT = H / "../../.."; exec((H / "ground_points.py").read_text().split("state = {")[0])      # vec, err, name, edge, ed
with contextlib.redirect_stdout(io.StringIO()): import region as R
ST = json.loads((ROOT / "work/placement/score/final-measure/stats.json").read_text()); A, SO, ED = ST["auto"], ST["south"], ST["edge"]
C = json.loads((ROOT / "work/margin-sources-580/classes-ocr.json").read_text())
def drawn(i):
    k, d = C[i]["kind"], C[i]["dates"]
    return "survey" if k.startswith("survey") else "none" if k == "none read" else "later" if d == "new" else "earlier" if d in ("old", "both") else "undated"
def tab(I, E): v = [E[i] for i in I if i in E]; return [len(v), sum(x > 600 for x in v), round(float(np.median(v))) if v else None]
O = {"single edge": {}, "relief, over 250 m from the shift": {}}
for a, s in (("south", True), ("elsewhere", False)):
    for k in ("earlier", "later", "undated", "survey", "none"):
        I = [i for i in ED if ED[i] == "single" and SO[i] == s and drawn(i) == k]
        if I: O["single edge"][f"{a}, {k}"] = dict(records=len(I), both_periods=sum(C[i]["dates"] == "both" for i in I), revised=sum(C[i]["kind"] == "survey, updated" for i in I), automatic=tab(I, A), points=tab(I, err))
for k in ("earlier", "later", "undated", "survey", "none"):
    for a, s in (("south", True), ("elsewhere", False)):
        d = [float(np.hypot(*R.R[i])) for i in R.R if drawn(i) == k and SO[i] == s]; O["relief, over 250 m from the shift"][f"{a}, {k}"] = [len(d), sum(x > 250 for x in d)]
O["south, survey, all edges, automatic"] = tab([i for i in ED if SO[i] and drawn(i) == "survey"], A)
t = O["single edge"]; p = lambda a, b: float(fisher_exact([[a[1], a[0] - a[1]], [b[1], b[0] - b[1]]])[1])
O["p, points, earlier v survey"] = {a: p(t[f"{a}, earlier"]["points"], t[f"{a}, survey"]["points"]) for a in ("south", "elsewhere")}
r = O["relief, over 250 m from the shift"]; e = [sum(x) for x in zip(r["south, earlier"], r["elsewhere, earlier"])]; al = [sum(x) for x in zip(*r.values())]; O["p, relief, earlier v rest"] = p(e, [al[0] - e[0], al[1] - e[1]])
spread = lambda s: max(math.dist(a, b) for a in vec[s] for b in vec[s]); hand = [s for s in err if s not in A]; good = [s for s in hand if spread(s) <= 600]
O["hand only"] = {k: {"settled": tab([s for s in good if k in ("all", ED[s])], err), "not settled": tab([s for s in hand if s not in good and k in ("all", ED[s])], err),
                      "typical, automatic and settled": round(float(np.median([A[i] for i in A if k in ("all", ED[i])] + [err[s] for s in good if k in ("all", ED[s])])))} for k in ("single", "double", "odd", "all")}
O["not settled"] = sorted(s for s in hand if s not in good); O["settled over 600"] = [name[s] for s in good if err[s] > 600]
(H / "sources.json").write_text(json.dumps(O, indent=1, ensure_ascii=False)); print(json.dumps({k: v for k, v in O.items() if k != "not settled"}, ensure_ascii=False).replace("}, ", "},\n"))
if __name__ == "__main__":
    import csv
    sv = {r["sheet"]: r["survey"] for r in csv.DictReader((ROOT / "work/indochine-100k/river-check/labels-2nd.csv").open())}; ph = {r["sheet"]: r["class"] for r in csv.DictReader((ROOT / "work/photo-dates-100k/classes.tsv").open(), delimiter="\t")}
    print("\nold label 'ground survey', note read as photographs:")
    for i in ED:
        if ED[i] == "single" and ph.get(i, "survey") == "survey" and sv.get(i) == "ground survey" and drawn(i) != "survey":
            print(name.get(i), "south" if SO[i] else "else", round(err.get(i, 0)), C[i]["kind"], "|", " / ".join(l for l in json.loads((ROOT / f"work/margin-sources-580/ocr/{i}.json").read_text())["lines"] if len(l) > 14)[:300])
