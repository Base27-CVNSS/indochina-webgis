"""Every number of section 5, from the last full run (modules-2026-12-23-a: every step on all 580 scans; the second copy of one sheet is left out, inputs/duplicates.json: 579 records, from the saved scans), by edge type.
The positions are those of the last step (vma_place/final.py), with the shift measured on the run itself (work/placement/score/final-measure). The operator's recorded answers are read where they were given (runs a and f). Writes results-numbers.json, results-sheets.tsv and the run's with-help.tsv; changes nothing else. Planted errors: work/placement/score/planted.py.
  VMA_MAIN=~/Work/Projects/vma-fresh-run/main PYTHONPATH=work/placement:scripts/indochine100k python3 docs/paper-placement/journal/results_numbers.py"""
import csv, json, math, os, sys
from collections import Counter, defaultdict
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; RUNS = REPO / "work/placement/runs"; RUN = RUNS / "modules-2026-12-23-a"; RUN_F = RUNS / "modules-2026-12-21-f"; RUN_A = RUNS / "modules-2026-12-21-a"
os.environ.update(VMA_RESULTS=str(RUN / "results"), VMA_TYPES=str(RUN / "types.json")); os.chdir(REPO)
import numpy as np
import accuracy_all as A
from scipy.stats import beta
A.L = json.loads((REPO / "work/placement/publish-run-f/live-before.json").read_text())      # "published" = the site before run f was loaded, 21 Dec
from scipy.interpolate import RBFInterpolator
from vma_place import final, judge
from old_runner import route_325 as R
rd = lambda p: json.loads(Path(p).read_text())
LAYERS = [RUN / "second-look", RUN / "results"]; HELP = [RUN_F / "typed", RUN_A / "helped-left", RUN_A / "helped"]
def saved(e, m, i, layers=LAYERS): return next((rd(p) for b in layers if (p := b / e / m / f"{i}.json").exists()), None)
L = lambda e, m, i: saved(e, m, i)["answer"]; OUT = {}; rng = np.random.default_rng(20261220); med = lambda v: round(float(np.median(v)))
TWICE = set(rd(REPO / "work/placement/inputs/duplicates.json")["sheets"]); rows = [r for r in csv.DictReader((RUN / "sheets.tsv").open(), delimiter="\t") if r["sheet"] not in TWICE]; edge = {r["sheet"]: r["edge_checked"] for r in rows}; ed = {r["sheet"]: r["edition"] for r in rows}; placed = {r["sheet"] for r in rows if r["decision"] == "placed"}; why = {r["sheet"]: r["reason"] for r in rows}
gcps = {i: L(ed[i], "verdict", i)["gcps"] for i in placed}; T = ("single", "double")
ci = lambda f, n: [round(100 * x, 1) for x in (0 if f == 0 else beta.ppf(.025, f, n - f + 1), 1 if f == n else beta.ppf(.975, f + 1, n - f))]
name = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]; EDGES = ("single", "double", "odd")

# 0. sheets placed with help: how, and the frame they got
LOOK = {("Vang - Vieng (W)", "1st"): [-375., -337.5, 200., 250.], ("Tourane (E)", "1st"): [262.5, 300., -150., -100.]}      # two_looks.py
find = lambda n, e: next(i for i in name if name[i] == n and ed.get(i) == e)
how = {l.split("\t")[0]: l.split("\t")[4] for l in (RUN_A / "with-help.tsv").read_text().splitlines()[1:]}
how |= {find(n, e): "one look" for n, e in (("Phu - Diên (W)", "1st"), ("Tourane (W)", "1st"), ("Phu Diên Châu (W)", "2nd"), ("Siem Réap (E)", "2nd"), *LOOK)}
how |= {find(n, "1st"): "typed numbers" for n in ("Phan - Rang (E)", "Stung - Treng (W)", "Haut - Donnaï")}
how = {i: h for i, h in how.items() if i not in placed}; left = [i for i in edge if i not in placed and i not in how]; frame, corner = {}, {}
for i, h in how.items():
    e = ed[i]; lay = [*HELP, *LAYERS] if h != "one look" else LAYERS; v = saved(e, "verdict", i, lay)
    if h == "one look": f = LOOK.get((name[i], e)) or v["answer"]["nearest"]["frame"]
    else: v = next(v for b in HELP if (v := saved(e, "verdict", i, [b])) and not v["declined"]); f = v["answer"]["frame"]
    frame[i] = f; corner[i] = {c: x["px"] for c, x in saved(e, "corners", i, lay)["answer"].items()}
# the last 12: placed by their printed degree lines, then looked at (docs/research/degree-lines-12.md). The affine map is cut to a km rectangle
CUT = {"Thakhek": [-127.5, -75, 0, 50], "Ron (W)": [-14.8, 37.5, 50, 100], "Kralanh (W)": [-300, -262.5, -400, -350], "Cao-Bang (W)": [0, 37.5, 600, 653], "Cao-Bang (E)": [37.5, 75, 600, 653], "Ban Sot (E)": [-187.5, -150, 100, 150], "Quang Ngai": [290.5, 341, -250, -200], "Kompong Thom (W)": [-150, -112.5, -500, -450], "Vientiane Ban Keun": [-362.9, -300, 80.4, 163.2], "Bac-Kan (W)": [-75, -37.5, 550, 600], "Than-Poun (W)": [150, 187.5, 500, 550], "Luân Châu": [-300, -225, 500, 550]}
for n, d in rd(REPO / "work/placement/answers/degree-lines/left.json").items():
    i, f, A2 = d["sheet"], CUT[n], np.array(d["affine_half_px_to_km"]); how[i] = "degree lines"; frame[i] = [float(x) for x in f]; left.remove(i)
    corner[i] = {c: ((np.linalg.inv(A2[:, :2]) @ (np.array([f["E" in c], f[2 + ("N" in c)]]) - A2[:, 2])) * d["full"]).tolist() for c in ("NW", "NE", "SE", "SW")}
# the records placed last (Section S3): by a look at the run's nearest claim, three by printed lines or ticks, whose points are recorded in score/auto-measure/annotations
FINAL = REPO / "work/placement/score/final-measure/printed"; GEO = lambda i: [f for f in rd(FINAL / f"{i}.json")["items"][0]["body"]["features"]]
for i in [i for i in left if (name[i], ed[i]) in (("Muong Hun Xieng Hung (W)", "1st"),)]:
    how[i] = "one look"; left.remove(i); frame[i] = L(ed[i], "verdict", i)["nearest"]["frame"]; corner[i] = {c: x["px"] for c, x in L(ed[i], "corners", i).items()}
from vma_place.shape import ORIGIN
from vma_place.grid import TO_DEGREES
for i in list(left):
    p = GEO(i); how[i] = "degree lines"; left.remove(i); corner[i] = {c: p[k]["properties"]["resourceCoords"] for c, k in (("NW", 0), ("NE", 2), ("SW", 6), ("SE", 8))}
    x, y = TO_DEGREES.transform(*np.array([p[k]["geometry"]["coordinates"] for k in (0, 2, 6, 8)]).T, direction="INVERSE"); frame[i] = [round(float(v), 2) for v in ((x[0] + x[2]) / 2000 - ORIGIN[0], (x[1] + x[3]) / 2000 - ORIGIN[0], (y[2] + y[3]) / 2000 - ORIGIN[1], (y[0] + y[1]) / 2000 - ORIGIN[1])]
assert not left and len(placed) == 533 and len(how) == 46, (left, len(placed), len(how))
for i in placed: frame[i] = L(ed[i], "verdict", i)["frame"]; corner[i] = {c: x["px"] for c, x in L(ed[i], "corners", i).items()}
points = {**gcps, **{i: judge.gcps(corner[i], frame[i]) for i in how}}
# the run's own positions (straight fit) carry the run's marks; what is published is the last step's: corners put right by a look, measured edges on
# the half kilometre, every corner tied to the grid (docs/research/joins-2026-12-21.md). Below, corner, frame and points are the published ones.
RAN = {i: (corner[i], frame[i], points[i]) for i in points}
for i in RAN: corner[i], frame[i], points[i] = final.position(i, corner[i], frame[i], how.get(i) == "degree lines")
MOVE = tuple(final.SHIFT)
for i in points:      # one source of positions for the paper: the final chain, on the printed origin, moved by the measured shift
    points[i] = [{"pixel": f["properties"]["resourceCoords"], "lonlat": [f["geometry"]["coordinates"][0] + MOVE[0] / (111320 * math.cos(math.radians(f["geometry"]["coordinates"][1]))), f["geometry"]["coordinates"][1] + MOVE[1] / 110574]} for f in GEO(i)]
curve = lambda px, to: RBFInterpolator(np.array(px, float), np.array(to, float), kernel="thin_plate_spline", degree=1)      # as the site draws the nine points
by_edge = lambda I: {e: sum(edge[i] == e for i in I) for e in EDGES} | {"all": len(I)}
def kind(w):
    """The group of Table 2: the first that applies."""
    return "corner" if any(x in w for x in ("corner not found", "shape objects", "km_box objects", "scale objects")) else "against" if "margin objects" in w or "diagram objects" in w else "one source"
OUT["outcome"] = {"records": by_edge(edge), "placed": by_edge(placed), "with help": by_edge(how), "left": by_edge(left), "why stopped": {f"{e}, {k}": n for (e, k), n in sorted(Counter((edge[i], kind(why[i])) for i in edge if i not in placed).items())}, "help by": {f"{h}, {edge_}": n for (h, edge_), n in sorted(Counter((h, edge[i]) for i, h in how.items()).items())}}
OUT["left"] = [{"name": name[i], "edition": ed[i], "edge": edge[i], "why": why[i]} for i in sorted(left, key=lambda i: (edge[i], name[i]))]
OUT["sources that agree"] = {e: dict(Counter(" + ".join(sorted(L(ed[i], "verdict", i)["by"])) for i in placed if edge[i] == e).most_common()) for e in EDGES}

# 1. distance to the reference, as in work/placement/score/full_run.py, with and without the blind fixes of 21 December
corpus = RUNS / "indochine-100k/2026-12-16-corpus-o"; r2 = {v["sheet"]: v for v in rd(corpus / "indochine-100k-2nd/routing.json")["placed"].values()}; r1 = {v["sheet"]: v for v in rd(corpus / "indochine-100k-1st/routing.json")["rows"].values()}
AUD = R.sheets(); FIX = rd(REPO / "work/placement/inputs/reference-corner-fixes.json")["sheets"]; FIX2 = rd(REPO / "work/placement/inputs/reference-fixes-2026-12-21.json")["sheets"]
def gap(ga, gb):
    f = [np.linalg.lstsq(np.array([[*x["pixel"], 1] for x in p], float), np.array([x["lonlat"] for x in p]), rcond=None)[0] for p in (ga, gb)]
    P = np.array([[*x["pixel"], 1] for x in [*ga, *gb]], float); d = P @ f[0] - P @ f[1]; lat = math.radians(float((P @ f[0])[:, 1].mean()))
    return float(np.hypot(d[:, 0] * 111320 * math.cos(lat), d[:, 1] * 110574).max())
km = lambda f, c: (1000 * f["E" in c], 1000 * f[2 + ("N" in c)])
def distance(i, late=False, given=None):
    q, f, g_ = given or (corner[i], frame[i], points[i])
    if ed[i] == "2nd": return gap(g_, r2[i]["gcps"]) if i in r2 else None
    x = FIX2.get(i, {}) if late else {}
    at = {c: v["new"] for c, v in AUD[i]["audit"].items() if v.get("ok") and v.get("new")} | {c: v["click"] for c, v in FIX.get(i, {}).items()} | {c: v["click"] for c, v in x.items() if c != "frame_km"} if i in AUD else {}
    g = x.get("frame_km", {}).get("read") or (r1.get(i, {}).get("frame") or {}).get("km")
    if not g or len(at) < 2: return None
    P = list(q.values()); k = sorted(at); return float(np.hypot(*(R.fit(P, [km(f, c) for c in q])(P) - R.fit([at[c] for c in k], [km(g, c) for c in k])(P)).T).max())
def score(I, late=False, ran=False):
    D = {i: d for i in I if (d := distance(i, late, RAN[i] if ran else None)) is not None}; near = lambda J: [sum(D[i] <= 100 for i in J), len(J)]
    return {**{e: near([i for i in D if edge[i] == e]) for e in EDGES}, "all": near(list(D)), "median": med(list(D.values())), "no reference": len(I) - len(D), "over 100": sorted(((name[i], edge[i], round(d)) for i, d in D.items() if d > 100), key=lambda x: -x[2])}
OUT["reference, as at the run"], OUT["reference, blind fixes of 21 Dec"] = score(placed, ran=True), score(placed, True, ran=True); OUT["reference, with help"], OUT["reference, with help, blind fixes"] = score(how), score(how, True); OUT["reference, all 580"], OUT["reference, all 580, blind fixes"] = score(edge), score(edge, True)
stopped = {}
for i in edge:      # what a stopped sheet's nearest claim would have given, on the run's own corners
    v = saved(ed[i], "verdict", i)
    if i in placed or not (n := (v["answer"] or {}).get("nearest")): continue
    q = {c: x["px"] for c, x in L(ed[i], "corners", i).items()}; d = distance(i, True, (q, n["frame"], n["gcps"])); stopped[i] = None if d is None else round(d)
OUT["stopped sheets, nearest claim v reference"] = sorted(((name[i], edge[i], d) for i, d in stopped.items() if d is not None), key=lambda x: x[2])
with (RUN / "with-help.tsv").open("w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(("sheet", "name", "edition", "edge", "how", "from_reference_m", "frame_km"))
    for i in sorted(how, key=lambda i: (how[i], name[i])): d = distance(i, True); w.writerow((i, name[i], ed[i], edge[i], how[i], "" if d is None else round(d, 1), " ".join(map(str, frame[i]))))

# 2. the records known to be filed in the wrong cell (Table S2)
bad = {"2nd": ("Kralanh (W)", "Kralanh (E)", "Banteai Srei (W)", "Banteai Srei (E)", "Khong (W)", "Ya Li (E)", "Ban Khana (W)"), "1st": ("Phu-Diên", "Vang-Vieng", "Xieng-Khouang", "Xieng-Thouang", "Xieng - Khouang", "Xieng - Thouang", "Vang - Vieng", "Phu - Diên", "Kralanh", "Pnom Koulen (E)")}
import re, unicodedata
key = lambda s: re.sub(r"[^a-z()]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()); want = {e: {key(x) for x in v} for e, v in bad.items()}
CELL = {e: rd(REPO / f"work/placement/inputs/catalogue-cells-{e}.json")["cells"] for e in ("1st", "2nd")}
def published(i):
    e = ed[i]
    if (e, i) not in A.pub or i not in A.L[e]["ann"] or i not in points: return None
    p = np.array([x["pixel"] for x in points[i]], float); return round(float(np.hypot(*(A.RT.bonne(A.B.warp(A.L[e]["ann"][i])(p)) - A.RT.bonne(np.array([x["lonlat"] for x in points[i]], float))).T).max()))
said = lambda i: next((c["said"] for c in L(ed[i], "verdict", i)["claims"] if c["frame"] == RAN[i][1]), {})
OUT["misfiled"] = [dict(name=name[i], edition=ed[i], edge=edge[i], outcome="placed" if i in placed else how.get(i, "left"), catalogue=CELL[ed[i]].get(i), frame=frame.get(i), by=L(ed[i], "verdict", i)["by"], why=why[i], from_published=published(i)) for i in edge if key(name[i]) in want[ed[i]] or key(name[i]).split("(")[0] in want[ed[i]]]
OUT["placed against the catalogue"] = [(name[i], ed[i], edge[i], CELL[ed[i]].get(i), frame[i]) for i in sorted(placed, key=name.get) if said(i).get("catalogue") == "objects"]

# 3. the ground: blind points on sheets drawn at random, scored on the positions of all 580, placed with help or without
RND = {"2nd": ("blind-561", "blind-print"), "1st": ("harm-test-325", "blind-print", "blind-mixed")}
def errors(folders, shift=(0., 0.)):
    out, short = {}, Counter()
    for fo in folders:
        for s, v in json.loads((A.ROOT / fo / "points.json").read_text())["sheets"].items():
            if s not in edge or ed[s] not in RND or (fo in RND["1st"] + RND["2nd"] and fo not in RND[ed[s]]): continue
            g = points[s]; f = curve([x["pixel"] for x in g], A.RT.bonne(np.array([x["lonlat"] for x in g], float)))
            e = [np.asarray(f(np.array([p["pixel"]], float)))[0] - A.RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0] + shift for p in v["pairs"]]
            if len(e) < 2 and s not in out: short[edge[s], "fewer than 2 points"] += 1
            if e: out.setdefault(s, []).extend(e)
    return {s: np.array(v) for s, v in out.items() if len(v) > 1}, {f"{a}, {b}": n for (a, b), n in short.items()}
def stat(Q):
    E = np.array([np.median(np.hypot(*o.T)) for o in Q.values()]); bs = [np.median(rng.choice(E, len(E))) for _ in range(5000)]; M = np.array([np.median(o, 0) for o in Q.values()]); bm = np.array([np.median(M[rng.integers(0, len(M), len(M))], 0) for _ in range(5000)]); P = np.concatenate([np.hypot(*o.T) for o in Q.values()]); n = int((E > 600).sum())
    loc = [np.hypot(*(o[a] - o[b])) / 2 ** .5 for o in Q.values() for a in range(len(o)) for b in range(a)]; dot = [o[a] @ o[b] for o in Q.values() for a in range(len(o)) for b in range(a)]
    return {"sheets": len(Q), "points": len(P), "median sheet error": [med(E), *(round(float(x)) for x in np.percentile(bs, [2.5, 97.5]))], "over 600": [n, *ci(n, len(E))], "point median": med(P), "points within 1, 2, 5 mm %": [round(100 * float((P <= t).mean())) for t in (100, 200, 500)], "local error": med(loc), "common shift share %": round(100 * float(np.mean(dot) / np.mean(P ** 2)), 1), "left over E, N": [[round(float(np.median(M[:, k])))] + [round(float(x)) for x in np.percentile(bm[:, k], [2.5, 97.5])] for k in (0, 1)]}
fold = tuple(dict.fromkeys(RND["2nd"] + RND["1st"])); Q, short = errors(fold); raw, _ = errors(fold, (-MOVE[0], -MOVE[1])); sv, sv_short = errors(("blind-survey",)); assert set(Q) == set(raw)
pick = lambda Q, e: {s: v for s, v in Q.items() if e in ("all", edge[s])}; err = lambda o: float(np.median(np.hypot(*o.T)))
OUT["ground, random sheets"] = {e: {**stat(pick(Q, e)), "without the correction": med([err(v) for v in pick(raw, e).values()]), "closer with it": sum(err(Q[s]) < err(raw[s]) for s in pick(Q, e))} for e in (*T, "all")}; OUT["random sheets left out"] = short
_P = np.hypot(*np.vstack(list(Q.values())).T); OUT["ground, point level, random sheets"] = {"points": len(_P), "median": med(_P), "p95": round(float(np.percentile(_P, 95))), "rmse_r": round(float(np.sqrt(np.mean(_P ** 2)))), "nssda 1.7308*rmse_r": round(float(1.7308 * np.sqrt(np.mean(_P ** 2))))}
OUT["ground, the 42 sheets of 20 December"] = {e: stat(pick(sv, e)) for e in T if len(pick(sv, e)) > 2}; OUT["left out of the 42"] = sv_short
OUT["ground, both"] = {e: stat(pick({**sv, **Q}, e)) for e in (*T, "all")}; OUT["sheets over 600"] = sorted((round(err(v)), name[s], edge[s], ed[s]) for s, v in {**sv, **Q}.items() if err(v) > 600)
# 4. rivers, stored answers (public positions)
river = defaultdict(Counter)
for s, w in A.sweep.items():
    if s in edge: river[edge[s]]["sheets"] += 1; o = w.get("off"); river[edge[s]]["no answer" if o is None else "within 300" if o <= 300 else "300-600" if o <= 600 else "over 600"] += 1
OUT["river"] = {e: dict(v) for e, v in river.items()}; both = [(A.sweep[s]["off"], err(v)) for s, v in {**sv, **Q}.items() if s in A.sweep and A.sweep[s].get("off") is not None]
OUT["river v clicks, random and the 42"] = {"both": len(both), "passed, good": sum(a <= 600 and b <= 600 for a, b in both), "passed, bad": sum(a <= 600 < b for a, b in both), "called, bad": sum(a > 600 < b for a, b in both), "called, good": sum(b <= 600 < a for a, b in both), "no answer, bad": sum(err(v) > 600 for s, v in {**sv, **Q}.items() if s not in A.sweep or A.sweep[s].get("off") is None), "no answer": sum(s not in A.sweep or A.sweep[s].get("off") is None for s in {**sv, **Q})}
near = [d for s in placed if (d := published(s)) is not None]
OUT["run v published, m"] = {"sheets": len(near), "median": med(near), "p95": round(float(np.percentile(near, 95))), "over 100": sum(x > 100 for x in near), "over 600": sum(x > 600 for x in near)}

# 5. corners against blind clicks
K, FR = defaultdict(list), defaultdict(list)
def off_frame(i, c, at):      # the clicked corner, sent to the ground by the published position, against the frame's own corner, in metres
    p, w = np.array([x["pixel"] for x in points[i]], float), [0, 500, 1000]; x0, x1, y0, y1 = frame[i]      # the nine points in km, NW first
    return float(np.hypot(*(curve(p, [((x0 * (1000 - u) + x1 * u), (y1 * (1000 - v) + y0 * v)) for v in w for u in w])(np.array([at], float))[0] - np.array(km(frame[i], c)))))
for r in ("", "-r2", "-r3"):
    W = REPO / "work/indochine-100k"; d, a = (next(iter([*W.glob(f"corner-clicks-561{r}-{k}.json")]), None) for k in ("draw", "answers"))
    if not (d and a): continue
    a = json.loads(a.read_text())
    for w in json.loads(d.read_text())["windows"]:
        x = a.get(str(w["i"]))
        if x and x["status"] == "click" and not w.get("repeat") and w["sheet"] in edge: c = L(ed[w["sheet"]], "corners", w["sheet"])[w["corner"]]; K[edge[w["sheet"]]].append((float("nan") if c["why"].startswith("none") else float(np.hypot(w["x0"] + x["x"] - c["px"][0], w["y0"] + x["y"] - c["px"][1])), name[w["sheet"]], w["corner"], w["sheet"] in placed)); w["sheet"] in placed and FR[edge[w["sheet"]]].append(off_frame(w["sheet"], w["corner"], (w["x0"] + x["x"], w["y0"] + x["y"])))
OUT["corners v blind clicks, px"] = {e: {"corners": len(v), "declined": sum(np.isnan(x[0]) for x in v), "median": round(float(np.nanmedian([x[0] for x in v])), 1), "over 12": [x for x in v if x[0] > 12]} for e, v in K.items()}
OUT["frame placement, m"] = {e: {"corners": len(v), "median": round(float(np.median(v)), 1), "p90": round(float(np.percentile(v, 90)), 1)} for e, v in {**FR, "all": sum(FR.values(), [])}.items()}
# 6. tests of difference, and one row per measured sheet for the figure
from scipy.stats import fisher_exact
over = lambda Q: (sum(err(v) > 600 for v in Q.values()), sum(err(v) <= 600 for v in Q.values())); off = lambda s: A.sweep.get(s, {}).get("off"); every = {**sv, **Q}
OUT["single v double, over 600, p"] = {"random": round(fisher_exact([over(pick(Q, "single")), over(pick(Q, "double"))])[1], 3)}
grp = {"rivers within 600 m": {s: v for s, v in every.items() if off(s) is not None and off(s) <= 600}, "no answer": {s: v for s, v in every.items() if off(s) is None}}
OUT["by river answer"] = {k: {"sheets": len(v), "over 600": [over(v)[0], *ci(over(v)[0], len(v))], "median": med([err(x) for x in v.values()]), "single": [over(pick(v, "single"))[0], len(pick(v, "single"))], "double": [over(pick(v, "double"))[0], len(pick(v, "double"))]} for k, v in grp.items()}; OUT["by river answer"]["p"] = round(fisher_exact([over(v) for v in grp.values()])[1], 6)
grr = {k: {s: v for s, v in g.items() if s in Q} for k, g in grp.items()}; OUT["by river answer, random only"] = {k: [over(v)[0], len(v)] for k, v in grr.items()}
# the budget of a typical point
OUT["budget %"] = {e: {k: round(100 * v ** 2 / OUT["ground, random sheets"][e]["point median"] ** 2, 1) for k, v in {"frame": OUT["frame placement, m"][e]["median"], "re-pointing 43 m": 43, "drafting 28 m": 28}.items()} for e in T}

with (Path(__file__).parent / "results-sheets.tsv").open("w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(("sheet", "edge", "random", "error_m", "error_without_correction_m", "east_m", "north_m", "river"))
    for s, v in sorted(every.items()): o = np.median(v, 0); w.writerow((s, edge[s], int(s in Q), round(err(v)), round(err(v + (-MOVE[0], -MOVE[1]))), round(o[0]), round(o[1]), "none" if off(s) is None else round(off(s))))
(Path(__file__).parent / "results-numbers.json").write_text(json.dumps(OUT, indent=1, ensure_ascii=False, default=float)); print(json.dumps(OUT, indent=None, ensure_ascii=False, default=float).replace('}, "', '},\n"'))
