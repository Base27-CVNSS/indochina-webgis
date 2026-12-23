"""The automatic error measure, rule docs/research/auto-measure.md (sha256 in ../auto-measure-rule.sha256).
Run from the vma-indochine root:
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/_retired/indochine100k python3 automeasure.py read | plant | score"""
import json, sys, random, copy, math
from pathlib import Path
from multiprocessing import get_context
import numpy as np
OUT = Path("work/placement/score/auto-measure"); OUT.mkdir(exist_ok=True)   # score.json here; read/ and plant/ are working folders
NEW = Path("work/placement/publish-tied/new")
ADDED = {f.name[:36]: json.loads(f.read_text()) for f in (OUT / 'annotations').glob('*.ann.json')}   # the 14 records added last (9 placed by the trial, 5 by degree lines)
NINE = sorted(set(ADDED) - set(json.loads((OUT / 'measure5.json').read_text())))   # the 9; the 5 were measured afterwards with the same rule (measure5.json)
G = {}

def editions():
    live = json.loads(Path("work/indochine-100k/live-compare/live.json").read_text())
    ed = {i: e for e in ("1st", "2nd") for i in live[e]["ann"]}
    for i in NINE: ed[i] = "2nd"
    return ed

def anns():
    a = {f.stem: json.loads(f.read_text()) for f in NEW.glob("*.json")}
    for i in NINE: a[i] = ADDED[i]
    return a

def setup():
    import river_bend as RB, river_sweep as RS
    L, lines, box, pics = RS.load()
    for i in NINE: pics[i] = str(OUT / "pictures" / f"{i}.jpg")   # rebuilt from the tile host by check9.py pics (not kept: third-party scans)
    G.update(RB=RB, lines=lines, box=box, pics=pics)

def one(job):
    sid, ann, tag = job
    RB = G["RB"]; RB.G["data"] = ({"2nd": {"ann": {sid: ann}}}, G["lines"], G["box"], G["pics"])
    return sid, tag, RB.one(sid)[1]

def run(jobs, folder):
    folder.mkdir(exist_ok=True); jobs = [j for j in jobs if not (folder / f"{j[0]}{j[2]}.json").exists()]
    print(len(jobs), "to read", flush=True)
    with get_context("fork").Pool(2) as pool:
        for n, (sid, tag, o) in enumerate(pool.imap_unordered(one, jobs), 1):
            (folder / f"{sid}{tag}.json").write_text(json.dumps(o))
            if n % 25 == 0: print(n, "of", len(jobs), flush=True)

def read():
    setup(); a = anns(); run([(i, a[i], "") for i in sorted(a)], OUT / "read")

def load(folder):
    return {f.stem: json.loads(f.read_text()) for f in folder.glob("*.json")}

def measure(got, ed, rng=None):
    """{sheet: dict} for the sheets in got, support pooled within each edition."""
    from scipy.spatial import cKDTree
    res = {}
    for e in ("1st", "2nd"):
        at, v, own, kind = [], [], [], []
        for s, o in got.items():
            if ed[s[:36]] != e: continue
            for q in o:
                for w in ("rivers", "hills"):
                    if q[w]: at.append(q["at"]); v.append(q[w]); own.append(s); kind.append(w)
        at, v, own, kind = np.array(at), np.array(v), np.array(own), np.array(kind)
        sup = np.array([(np.hypot(*(v[n] - v[i]).T) <= 500).sum() - 1 >= 2 for i, n in enumerate(cKDTree(at).query_ball_point(at, 9000))])
        d = np.hypot(*v.T)
        for s in sorted(set(own)):      # sorted: a set of text is ordered anew in each process, which moved the seeded intervals
            m = own == s; k = m & sup; ok = k.sum() >= 3 and k.sum() >= .5 * m.sum()
            r = dict(edition=e, readings=int(m.sum()), supported=int(k.sum()), measured=bool(ok))
            if ok:
                r["error_m"] = float(np.median(d[k])); r["vector"] = [float(x) for x in np.median(v[k], 0)]
                if rng is not None:
                    b = [np.median(rng.choice(d[k], k.sum())) for _ in range(1000)]; r["interval_m"] = [float(np.percentile(b, 5)), float(np.percentile(b, 95))]
                for w in ("rivers", "hills"):
                    kw = k & (kind == w)
                    if kw.sum() >= 3: r[w] = [float(x) for x in np.median(v[kw], 0)]
            res[s] = r
        if rng is not None:
            res[f"_series_{e}"] = dict(vector=[float(x) for x in np.median(v[sup], 0)], supported=int(sup.sum()))
            loo = []
            for s in sorted(set(own)):      # sorted: a set of text is ordered anew in each process, which moved the seeded intervals
                k = np.where((own == s) & sup)[0]
                if len(k) >= 4:
                    for j in k: loo.append(float(np.hypot(*(v[j] - np.median(v[k[k != j]], 0)))))
            res[f"_loo_{e}"] = dict(n=len(loo), median_m=float(np.median(loo)) if loo else None)
    return res

def shifted(ann, dx, dy):
    a = copy.deepcopy(ann)
    for f in a["items"][0]["body"]["features"]:
        lon, lat = f["geometry"]["coordinates"][:2]
        f["geometry"]["coordinates"] = [lon + dx / (111320 * math.cos(math.radians(lat))), lat + dy / 110574]
    return a

def plan():
    base = measure(load(OUT / "read"), editions())
    pool = sorted(s for s, r in base.items() if not s.startswith("_") and r["measured"])
    g = random.Random("auto-measure"); pick = g.sample(pool, 40); out = []
    for s in pick:
        t = g.uniform(0, 2 * math.pi)
        for size in (300, 600, 1000): out.append((s, size * math.cos(t), size * math.sin(t), size))
    return out

def plant():
    setup(); a = anns(); jobs = [(s, shifted(a[s], dx, dy), f"+{size}") for s, dx, dy, size in plan()]
    run(jobs, OUT / "plant")

def score():
    ed = editions(); got = load(OUT / "read"); base = measure(got, ed, np.random.default_rng(0)); res = {"base": base}
    P = load(OUT / "plant"); rows = []
    for s, dx, dy, size in plan():
        g = {k: v for k, v in got.items() if k != s}; g[s] = P[f"{s}+{size}"]; m = measure(g, ed)[s]
        rec = m["measured"] and math.hypot(m["vector"][0] - base[s]["vector"][0] - dx, m["vector"][1] - base[s]["vector"][1] - dy) <= 150
        rows.append(dict(sheet=s, size=size, shift=[dx, dy], measured=m["measured"], vector=m.get("vector"), recovered=bool(rec)))
    res["planted"] = rows
    sh = [r for r in base.values() if isinstance(r, dict) and "rivers" in r and "hills" in r]
    rh = [math.hypot(r["rivers"][0] - r["hills"][0], r["rivers"][1] - r["hills"][1]) for r in sh]
    sheets = {s: r for s, r in base.items() if not s.startswith("_")}
    summary = dict(sheets=len(sheets), measured=sum(r["measured"] for r in sheets.values()),
                   measured_by_edition={e: sum(r["measured"] for r in sheets.values() if r["edition"] == e) for e in ("1st", "2nd")},
                   planted_recovered=f"{sum(r['recovered'] for r in rows)} of {len(rows)}", planted_measured=f"{sum(r['measured'] for r in rows)} of {len(rows)}",
                   rivers_v_hills=dict(sheets=len(rh), median_m=float(np.median(rh)) if rh else None),
                   series={e: base[f"_series_{e}"] for e in ("1st", "2nd")}, leave_one_out={e: base[f"_loo_{e}"] for e in ("1st", "2nd")},
                   median_error_measured=float(np.median([r["error_m"] for r in sheets.values() if r["measured"]])),
                   over_600=sum(r["measured"] and r["error_m"] > 600 for r in sheets.values()))
    res["summary"] = summary; (OUT / "score.json").write_text(json.dumps(res, indent=1)); print(json.dumps(summary, indent=1))

if __name__ == "__main__":
    {"read": read, "plant": plant, "score": score}[sys.argv[1]]()
