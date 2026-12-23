"""Analyses asked by review round 9 (plan: docs/research/review-r9-analyses.md). Local data only.
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/review_r9.py"""
import contextlib, glob, io, json, math, os
from collections import Counter, defaultdict
import numpy as np
from pyproj import Geod, Transformer
import accuracy_all as A
RT, ROOT, B = A.RT, A.ROOT, A.B
REPO = ROOT.parents[1]; RUN = REPO / "work/placement/runs/indochine-100k/2026-12-15-corpus-j2"
res = {}; C = np.array([514., -27.])
FOLD = {"2nd": ("blind-561", "blind-print"), "1st": ("harm-test-325", "blind-print", "blind-mixed")}

# ---------- 1 ellipsoid ----------
K = "+ellps=clrk80ign +no_defs"; E84 = "+ellps=WGS84 +no_defs"
c2x = Transformer.from_crs("+proj=longlat " + K, "+proj=geocent " + K, always_xy=True)
w2x = Transformer.from_crs("+proj=longlat " + E84, "+proj=geocent " + E84, always_xy=True)
x2w = Transformer.from_crs("+proj=geocent " + E84, "+proj=longlat " + E84, always_xy=True)
O = (105.8397, 21.0325); T0 = np.array(w2x.transform(*O, 0.)) - np.array(c2x.transform(*O, 0.))
def ell(lon, lat):
    lo, la, _ = x2w.transform(*(np.array(c2x.transform(lon, lat, 0.)) + T0))
    return np.array([(lo - lon) * 111320 * math.cos(math.radians(lat)), (la - lat) * 110574])
import grid_terrain_read_561 as GT
old = {r["sheet"]: r for r in json.loads((ROOT / "terrain-pool-read-561.json").read_text())["rows"]}; new = {}
for f in sorted(glob.glob(str(ROOT / "terrain-grid-561.part*.json"))):
    for r in json.loads(open(f).read()): new[r["sheet"]] = r
os.chdir(REPO.parent / "vietnam-map-archive")     # the per-sheet frame files sit in the main checkout
pool = [r for i, r in new.items() if "error" not in r and old[i]["accepted"] and r["accepted"] and GT.frame_fits(i)]
os.chdir(REPO)
obs = np.array([[r["east_m"], r["north_m"]] for r in pool]); F = np.array([ell(r["centre_lon"], r["centre_lat"]) for r in pool])
def loo(y): return np.array([np.hypot(*(y[i] - np.median(np.delete(y, i, 0), 0))) for i in range(len(y))])
a, b = loo(obs), loo(obs - F); c2 = np.median(obs - F, 0)
res["1_datum"] = dict(sheets=len(pool), translation=dict(shift=np.median(obs, 0).round(1).tolist(), loo_median=round(float(np.median(a)), 1), loo_p90=round(float(np.percentile(a, 90)), 1)),
    ellipsoid_plus_shift=dict(shift=c2.round(1).tolist(), loo_median=round(float(np.median(b)), 1), loo_p90=round(float(np.percentile(b, 90)), 1)),
    gain_pct=round(100 * (1 - float(np.median(b) / np.median(a))), 1), field_north_p5_p95=np.percentile(F[:, 1], [5, 95]).round(0).tolist())
cen = {}
def centre(ed, sid):
    if (ed, sid) not in cen: cen[ed, sid] = np.mean([x["geometry"]["coordinates"] for x in A.L[ed]["ann"][sid]["items"][0]["body"]["features"]], 0)
    return cen[ed, sid]
def weighted(ed, f, only=None):
    N = Counter(A.group(ed, s) for e, s in A.pub if e == ed); N.pop("not in run", 0); g = defaultdict(list)
    for (e, sid), ps in P[ed].items():
        if e == ed and len(ps) >= 2 and A.group(ed, sid) in N: g[A.group(ed, sid)].append(float(np.median([np.hypot(*(np.array(x) + f(sid))) for k, x in ps])))
    stat = lambda d: A.wmed(np.concatenate([d[k] for k in d]), np.concatenate([np.full(len(d[k]), N[k] / len(d[k])) for k in d]))
    rng = np.random.default_rng(561); bs = [stat({k: rng.choice(v, len(v)) for k, v in g.items()}) for _ in range(5000)]
    return [round(stat(g), 1), *np.percentile(bs, [2.5, 97.5]).round(1).tolist()]
P = {ed: A.points(FOLD[ed]) for ed in FOLD}
res["1_datum"]["blind_weighted_median"] = {ed: dict(translation=weighted(ed, lambda s: 0), ellipsoid_plus_shift=weighted(ed, lambda s: c2 + ell(*centre(ed, s)) - C)) for ed in FOLD}
res["1_datum"]["residual_north_by_distance_from_hanoi"] = {}
for ed in FOLD:
    d, n0, n1 = [], [], []
    for (e, s), ps in P[ed].items():
        if e != ed or len(ps) < 2: continue
        c = centre(ed, s); m = np.median([x for k, x in ps], 0)[1]; d.append(Geod(ellps="WGS84").inv(*O, *c)[2] / 1000); n0.append(-m); n1.append(-(m + (c2 + ell(*c) - C)[1]))
    d, n0, n1 = map(np.array, (d, n0, n1)); far = d > 700
    res["1_datum"]["residual_north_by_distance_from_hanoi"][ed] = dict(near=[int((~far).sum()), round(float(np.median(n0[~far]))), round(float(np.median(n1[~far])))], over_700_km=[int(far.sum()), round(float(np.median(n0[far]))), round(float(np.median(n1[far])))])

# ---------- 5 correction alone ----------
res["5_correction"] = {}
for ed in FOLD:
    S = {s: np.array([x for k, x in ps], float) for (e, s), ps in P[ed].items() if e == ed and len(ps) >= 2 and A.group(ed, s) != "not in run"}
    w, wo = ([float(np.median(np.hypot(*(o - k).T))) for o in S.values()] for k in (0 * C, C))
    res["5_correction"][ed] = dict(sheets=len(S), without=round(float(np.median(wo))), with_=round(float(np.median(w))), closer=int(sum(x < y for x, y in zip(w, wo))))
J = A.points(("blind-561",)); S = {s: np.array([x for k, x in ps], float) for (e, s), ps in J.items() if e == "2nd" and len(ps) >= 2}
w, wo = ([float(np.median(np.hypot(*(o - k).T))) for o in S.values()] for k in (0 * C, C))
res["5_correction"]["2nd, first blind test only"] = dict(sheets=len(S), without=round(float(np.median(wo))), with_=round(float(np.median(w))), closer=int(sum(x < y for x, y in zip(w, wo))))

# ---------- 4 support ----------
ro = json.loads((RUN / "indochine-100k-2nd/routing.json").read_text()); placed = {v["sheet"]: n for n, v in ro["placed"].items()}
cell3 = json.loads((ROOT / "margin-cell3-561.json").read_text())["sheets"]
MW = REPO.parent / "vietnam-map-archive/work/indochine-100k"; ax = defaultdict(lambda: defaultdict(int))
for v in json.loads((MW / "tick-v3-all/accepts.json").read_text()).values(): ax[v["map_id"]][v["axis"]] += bool(v["accepted"])
nm = {s["sheet"]: s["name"] for s in json.loads((ROOT / "grid-trial-561-v2.json").read_text())["sheets"]}; dup = [n for n, k in Counter(nm.values()).items() if k > 1]
rev = json.loads((ROOT / "twin-check-561.json").read_text()); tc = {c["sheet"]: c["twin_verdict"] for c in json.loads((RUN / "triage-cards.json").read_text()) if c["edition"] == "2nd"}
D = {s for s in placed if nm[s] not in dup and cell3.get(nm[s], {}).get("mismatch") is False}; Ti = {s for s in placed if ax[s]["longitude"] and ax[s]["latitude"]}; Tw = {s for s in placed if tc.get(s) == "confirm"}
res["4_support"] = dict(placed=len(placed), diagram=len(D), ticks_both_axes=len(Ti), diagram_or_ticks=len(D | Ti), twin=len(Tw), any_of_three=len(D | Ti | Tw), none_of_print=len(placed) - len(D | Ti), none=len(placed) - len(D | Ti | Tw), ticks_any=sum(bool(ax[s]["longitude"] or ax[s]["latitude"]) for s in placed), tick_min2_both=sum(ax[s]["longitude"] >= 2 and ax[s]["latitude"] >= 2 for s in placed))

# ---------- 3: review_r9_plants.py (needs torch)
res["3_two_cells"] = json.loads((ROOT / "river-check/review-r9-plants.json").read_text())

# ---------- 7 warned ----------
lab = A.lab; t = {}
for ed in FOLD:
    for (e, s), ps in P[ed].items():
        if e == ed and len(ps) >= 2 and A.group(ed, s) != "not in run": q = t.setdefault((ed, A.group(ed, s)), [0, 0]); q[0] += 1; q[1] += np.median([A.size(x) for k, x in ps]) > 600
res["7_warned"] = {f"{e} {g}": dict(public=sum(1 for ee, s in A.pub if ee == e and A.group(e, s) == g), tested=int(v[0]), over_600=int(v[1])) for (e, g), v in t.items()}
res["7_labels"] = dict(Counter(r["label"] for r in lab.values()))

(ROOT / "river-check/review-r9.json").write_text(json.dumps(res, indent=1, ensure_ascii=False)); print(json.dumps(res, indent=1, ensure_ascii=False))
