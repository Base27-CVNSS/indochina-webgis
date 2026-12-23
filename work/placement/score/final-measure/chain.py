"""One chain from the final run to the shift and the errors. Rule: docs/research/final-measure-2026-12-23.md. Run from the repo root, in this order:
  VMA_MAIN=... PYTHONPATH=work/placement:work/placement/score/auto-measure:scripts/indochine100k:scripts/_retired/indochine100k python3 work/placement/score/final-measure/chain.py positions | read | plant | score"""
import copy, csv, json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import automeasure as AM
RUN = Path("work/placement/runs/modules-2026-12-23-a"); OUT = Path("work/placement/score/final-measure"); PRINTED = OUT / "printed"
OLD = np.array([514.0, -27.0])      # the shift inside the positions published on 21 December
rd = lambda p: json.loads(Path(p).read_text())
TWICE = set(rd("work/placement/inputs/duplicates.json")["sheets"])      # a second copy of a sheet: left out, since its readings would support its twin
ROWS = {r["sheet"]: r for r in csv.DictReader((RUN / "sheets.tsv").open(), delimiter="\t") if r["sheet"] not in TWICE}; ED = {i: r["edition"] for i, r in ROWS.items()}
EDGE = {i: r["edge_checked"] for i, r in ROWS.items()}; AUTO = {i for i, r in ROWS.items() if r["decision"] == "placed"}
def layer(m, i): return next(rd(p) for b in ("second-look", "results") if (p := RUN / b / ED[i] / m / f"{i}.json").exists())["answer"]
def features(a): return a["items"][0]["body"]["features"]
def moved(a, d):
    """The annotation with every point moved by d (m east, north)."""
    a = copy.deepcopy(a)
    for f in features(a):
        lon, lat = f["geometry"]["coordinates"][:2]; f["geometry"]["coordinates"] = [lon + d[0] / (111320 * math.cos(math.radians(lat))), lat + d[1] / 110574]
    return a
def positions():
    from vma_place import final
    PRINTED.mkdir(exist_ok=True); pub = {**AM.ADDED, **AM.anns()}; assert set(pub) - TWICE == set(ROWS); far = []
    for i in ROWS:
        a = copy.deepcopy(pub[i])
        if i in AUTO:
            final.SHIFT = tuple(OLD); p = final.position(i, {c: x["px"] for c, x in layer("corners", i).items()}, layer("verdict", i)["frame"])[2]
            a["items"][0]["body"]["features"] = [{"type": "Feature", "properties": {"resourceCoords": q["pixel"]}, "geometry": {"type": "Point", "coordinates": q["lonlat"]}} for q in p]
            far.append(max(math.hypot((x["geometry"]["coordinates"][0] - y["geometry"]["coordinates"][0]) * 105000, (x["geometry"]["coordinates"][1] - y["geometry"]["coordinates"][1]) * 110574) for x, y in zip(features(a), features(pub[i]))))
        (PRINTED / f"{i}.json").write_text(json.dumps(moved(a, -OLD)))
    print(len(ROWS), "positions,", len(AUTO), "from the run; same as published to 0.1 m:", sum(x < .1 for x in far))
def printed(): return {f.stem: rd(f) for f in sorted(PRINTED.glob("*.json")) if f.stem not in TWICE}
def setup():
    AM.setup()
    for i in AM.ADDED: AM.G["pics"][i] = str(AM.OUT / "pictures" / f"{i}.jpg")
    miss = [i for i in ROWS if not Path(AM.G["pics"].get(i, "x")).exists()]; assert not miss, miss
def run(jobs, folder, workers=3):
    from multiprocessing import get_context
    folder.mkdir(exist_ok=True); jobs = [j for j in jobs if not (folder / f"{j[0]}{j[2]}.json").exists()]; print(len(jobs), "to read", flush=True)
    with get_context("fork").Pool(workers) as pool:
        for n, (s, tag, o) in enumerate(pool.imap_unordered(AM.one, jobs), 1):
            (folder / f"{s}{tag}.json").write_text(json.dumps(o)); n % 25 or print(n, "of", len(jobs), flush=True)
def read(): setup(); a = printed(); run([(i, a[i], "") for i in a], OUT / "read")
def supported(got):
    """{sheet: (supported readings, their kind, number of readings)}, pooled within an edition, as automeasure.measure."""
    out = {}
    for e in ("1st", "2nd"):
        R = [(q["at"], q[w], s, w) for s in sorted(got) if ED[s] == e for q in got[s] for w in ("rivers", "hills") if q[w]]
        at, v, own, kd = np.array([r[0] for r in R]), np.array([r[1] for r in R]), np.array([r[2] for r in R]), np.array([r[3] for r in R])
        sup = np.array([(np.hypot(*(v[n] - v[i]).T) <= 500).sum() - 1 >= 2 for i, n in enumerate(cKDTree(at).query_ball_point(at, 9000))])
        for s in sorted(set(own)): m = own == s; out[s] = (v[m & sup], kd[m & sup], int(m.sum()))
    return out
ok = lambda x: len(x[0]) >= 3 and len(x[0]) >= .5 * x[2]
def plan(M):
    import random
    g = random.Random("auto-measure"); out = []
    for s in g.sample(sorted(M), 40):
        t = g.uniform(0, 2 * math.pi)
        for size in (300, 600, 1000): out.append((s, (size * math.cos(t), size * math.sin(t)), size))
    return out
def plant():
    M = [s for s, x in supported({s: o for s, o in AM.load(OUT / "read").items() if s not in TWICE}).items() if ok(x)]; setup(); a = printed(); run([(s, moved(a[s], d), f"+{size}") for s, d, size in plan(M)], OUT / "plant")
def score():
    got = {s: o for s, o in AM.load(OUT / "read").items() if s not in TWICE}; assert set(got) == set(ROWS); S = supported(got); M = {s: x for s, x in S.items() if ok(x)}; I = sorted(M); X = np.array([M[s][0].mean(0) for s in I]); rng = np.random.default_rng(0)
    shift = -np.round(np.median(X, 0)); B = -np.array([np.median(X[rng.integers(0, len(X), len(X))], 0) for _ in range(5000)]); out = {}
    for s in sorted(ROWS):
        v, kd, n = S.get(s, (np.empty((0, 2)), np.empty(0), 0)); r = dict(edition=ED[s], edge=EDGE[s], automatic=s in AUTO, readings=n, supported=len(v), measured=s in M)
        if s in M:
            w = v + shift; r |= dict(error_m=float(np.median(np.hypot(*w.T))), vector=np.median(w, 0).tolist(), net=w.mean(0).tolist(), before_m=float(np.median(np.hypot(*v.T))))
            for k in ("rivers", "hills"):
                if (kd == k).sum() >= 3: r[k] = np.median(w[kd == k], 0).tolist()
        out[s] = r
    med = lambda J: (-np.median(np.array([M[s][0].mean(0) for s in J]), 0)).round(1).tolist(); E = np.array([out[s]["error_m"] for s in I]); H = np.array([out[s]["before_m"] for s in I]); held = []
    for _ in range(1000):
        p = rng.permutation(len(I)); a, b = p[:len(I) // 2], p[len(I) // 2:]; sh = -np.median(X[a], 0); held.append(np.median([np.median(np.hypot(*(M[I[j]][0] + sh).T)) for j in b]))
    rows = []
    for s, d, size in plan(I) if (OUT / "plant").exists() else []:
        x = supported({**got, s: rd(OUT / "plant" / f"{s}+{size}.json")}).get(s); good = bool(x and ok(x)); gap = float(np.hypot(*(np.median(x[0], 0) + shift - out[s]["vector"] - np.array(d)))) if good else None; rows.append(dict(sheet=s, size=size, measured=good, off_m=gap))
    rh = [math.dist(r["rivers"], r["hills"]) for r in out.values() if "rivers" in r and "hills" in r]; g = [r["off_m"] for r in rows if r["measured"]]
    left = {k: round(float(np.median(np.hypot(*(X + np.array(d)).T)))) for k, d in {"none": (0, 0), "survey 1931": (370, 0), "flag tower": (496, -33), "earlier value": OLD, "used": shift}.items()}
    summ = dict(run=RUN.name, records=len(out), measured=len(I), placed_and_measured=len(AUTO & set(I)), shift=shift.tolist(), shift_95=np.percentile(B, [2.5, 97.5], 0).round().tolist(), shift_mean=(-X.mean(0)).round().tolist(),
        shift_by={**{e: med([s for s in I if ED[s] == e]) for e in ("1st", "2nd")}, **{e: med([s for s in I if EDGE[s] == e]) for e in ("single", "double")}}, displacement_left=left,
        median_error=float(np.median(E)), median_error_95=np.percentile(np.median(rng.choice(E, (10000, len(E))), 1), [2.5, 97.5]).round(1).tolist(), up_to_200=int((E <= 200).sum()), up_to_600=int((E <= 600).sum()), over_600=int((E > 600).sum()),
        printed_origin=dict(median=float(np.median(H)), p5_95=np.percentile(H, [5, 95]).round().tolist(), up_to_625=int((H <= 625).sum())), closer_after=int((E < H).sum()), held_out_half=dict(median=float(np.median(held)), p5_95=np.percentile(held, [2.5, 97.5]).round(1).tolist()),
        rivers_v_relief=dict(sheets=len(rh), median=float(np.median(rh))), planted=dict(cases=len(rows), measured=len(g), within_150=sum(x <= 150 for x in g), median=float(np.median(g)) if g else None, p90=float(np.percentile(g, 90)) if g else None, largest=max(g) if g else None))
    (OUT / "measure.json").write_text(json.dumps(dict(summary=summ, planted=rows, sheets=out), indent=1)); print(json.dumps(summ, indent=1))
if __name__ == "__main__": {"positions": positions, "read": read, "plant": plant, "score": score}[sys.argv[1]]()
