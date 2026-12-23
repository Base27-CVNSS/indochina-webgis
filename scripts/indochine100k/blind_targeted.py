"""Targeted blind test of the least-known public sheets (rule: docs/research/blind-test-targeted.md). Page and clicks are blind_harm_325's.
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/blind_targeted.py draw | estimate
  ... VMA_TILES_R2=1 ... fetch   (half-size pictures, tiles host only)
  ... serve                      (http://127.0.0.1:8840)
  ... score                      (once, when the sitting is over)
Run from the vma-indochine root."""
import collections, json, math, random, sys
import numpy as np
from scipy.stats import binomtest
import accuracy_all as A, blind_mixed as M, click_referee as CR

M.W, M.SEED, M.PORT, M.EVERY, M.REPEATS = M.ROOT / "blind-targeted", "targeted1", 8840, 6, 5
W, B, RT, L = M.W, M.B, M.RT, A.L
RUN = M.REPO / "work/placement/runs/indochine-100k/2026-12-15-corpus-j2"
N = {"1st operator": (15, 4), "2nd operator": (6, 2), "2nd warned": (11, 3), "2nd rest": (4, 2)}
SHOWN = (*CR.FOLDERS, "blind-bend"); FAR = 600

def shown():
    return {s for f in SHOWN for s in json.loads((M.ROOT / f / "points.json").read_text())["sheets"]}

def stratum():
    run = {ed: {v["sheet"] for v in json.loads((RUN / f"indochine-100k-{ed}/routing.json").read_text())["placed"].values()} for ed in ("1st", "2nd")}
    return {(ed, s): f"{ed} operator" if s not in run[ed] else f"{ed} {A.group(ed, s)}" for ed, s in A.pub}

def ring(ann): return np.array([g["geometry"]["coordinates"] for g in ann["items"][0]["body"]["features"]], float).mean(0)

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    cards = {c["sheet"]: c for c in json.loads((RUN / "triage-cards.json").read_text())}; seen = shown(); G = {g: [] for g in N}
    def key(ed, s):
        lon, lat = ring(L[ed]["ann"][s]); c = cards.get(s, {})
        return (int(np.searchsorted([13, 16, 20], lat)), int(lon >= 105), "|".join(sorted((c.get("lineage") or {}).get("survey_kinds") or [])), str(c.get("twin_verdict")), s)
    for (ed, s), g in stratum().items():
        if g in N and s not in seen: G[g].append((key(ed, s), s))
    take, spare, pop = {}, {}, {}
    for g, (n, extra) in N.items():
        x = [s for _, s in sorted(G[g])]; pop[g] = len(x); rng = random.Random(f"{M.SEED}:{g}")
        k = len(x) / n; u = rng.random() * k; take[g] = [x[int(u + i * k)] for i in range(n)]; assert len(set(take[g])) == n
        spare[g] = rng.sample([s for s in x if s not in take[g]], extra)
    order = [s for v in take.values() for s in v]; random.Random(f"{M.SEED}:order").shuffle(order)
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!points.json\n!score.json\n!.gitignore\n")
    names = {s: n for (_, s), n in A.pub.items()}
    out.write_text(json.dumps(dict(seed=M.SEED, population=pop, groups=take, reserve_by=spare, reserve=[s for v in spare.values() for s in v], order=order,
                                   names={s: names[s] for v in (*take.values(), *spare.values()) for s in v}), indent=1, ensure_ascii=False))
    print("eligible", pop, "drawn", {g: len(v) for g, v in take.items()})

def member(d): return {s: g for k in ("groups", "reserve_by") for g, v in d[k].items() for s in v}

def queue(points=None):
    d = json.loads((W / "draw.json").read_text()); q = list(d["order"])
    if points:
        g = member(d); used = collections.Counter(); i = 0
        while i < len(q):
            v = points["sheets"].get(q[i], {}); r = d["reserve_by"][g[q[i]]]
            if v.get("done") and len(v["pairs"]) < 2 and used[g[q[i]]] < len(r): q.append(r[used[g[q[i]]]]); used[g[q[i]]] += 1
            i += 1
    return q

def misses(ann, pairs):
    px = np.array([p["pixel"] for p in pairs], float); lat, lon = np.array([p["modern"] for p in pairs], float).T
    return np.hypot(*(RT.bonne(B.warp(ann)(px)) - RT.bonne(np.c_[lon, lat])).T)

def setup():
    d = json.loads((W / "draw.json").read_text()); ids = d["order"] + d["reserve"]; g = member(d)
    ann = {s: L[g[s][:3]]["ann"][s] for s in ids}
    sizes = {s: [a["items"][0]["target"]["source"][k] for k in ("width", "height")] for s, a in ann.items()}
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE, B.SEED, B.PER_SHEET = W, W / "pictures", W / "points.json", M.PORT, 0, M.SEED, 3
    B.published, B.sheet_sizes = lambda s: ann[s], lambda: sizes
    B.sheet_names = lambda: {s: f"sheet {n:02d}" for n, s in enumerate(ids, 1)}                # names hidden
    B.enough = lambda s, pairs: len(pairs) == 2 and len({bool(m > FAR) for m in misses(ann[s], pairs)}) == 1
    M.queue = queue
    B.queue, B.repeat_due, B.undo_is_repeat, B.reset_repeats = queue, M.repeat_due, M.undo_is_repeat, M.reset_repeats
    return d, ann, sizes

def estimate():
    from PIL import Image
    import river_sweep as RS
    d, ann, sizes = setup(); pics = RS.load()[3]; (W / "pictures").mkdir(exist_ok=True); need = []
    for s in d["order"] + d["reserve"]:
        out = W / "pictures" / f"{s}.jpg"
        if not out.exists() and s in pics and abs(Image.open(pics[s]).width - sizes[s][0] / 2) <= 2: out.write_bytes(open(pics[s], "rb").read())
        if not out.exists(): need.append(s)
    c = lambda ids: sum(math.ceil(sizes[s][0] / 512) * math.ceil(sizes[s][1] / 512) + 1 for s in ids)
    a = [s for s in need if s in d["order"]]
    print(f"drawn {len(d['order'])}: {len(a)} pictures to fetch, about {c(a)} requests; spares: {len(need) - len(a)} pictures, about {c([s for s in need if s not in a])}, only if used")

def share(bad, n):
    c = binomtest(bad, n).proportion_ci(method="exact"); return [round(100 * float(x), 1) for x in (c.low, c.high)]

def summary(r, left):
    if not r: return dict(scored=0, left=left)
    m = np.array([x["miss"] for x in r]); k = int((m > FAR).sum()); rng = np.random.default_rng(561)
    q = np.percentile([np.median(rng.choice(m, len(m))) for _ in range(10000)], [2.5, 97.5])
    return dict(scored=len(m), left=left, median_m=round(float(np.median(m))), interval_m=[round(float(x)) for x in q], over_600=k, over_600_interval_pct=share(k, len(m)), over_600_with_left=f"{k + left} of {len(m) + left}")

def edition(ed, rows, d):
    """Scored sheets stand for themselves; a sample (the new one, or Table 4's random ones) stands for the rest of its group."""
    st = stratum(); P = A.points(SHOWN); med = {k: float(np.median([A.size(e) for _, e in v])) for k, v in P.items() if len(v) >= 2}
    rnd = {"2nd": ("blind-561", "blind-print"), "1st": ("harm-test-325", "blind-print", "blind-mixed")}[ed]
    rs = {s for f in rnd for s in json.loads((M.ROOT / f / "points.json").read_text())["sheets"]}
    fixed, samples, lost = [], {}, 0; seen = shown()
    for g in sorted({v for k, v in st.items() if k[0] == ed}):
        ids = [s for (e, s), v in st.items() if e == ed and v == g]
        if g in N:
            fixed += [med[ed, s] for s in ids if (ed, s) in med]; lost += sum(s in seen and (ed, s) not in med for s in ids)
            samples[g] = ([r["miss"] for r in rows if r["group"] == g], d["population"][g])
        else: samples[g] = ([med[ed, s] for s in ids if s in rs and (ed, s) in med], len(ids))
    assert all(v for v, _ in samples.values()), "a group has no scored sheet"
    def stat(S):
        v = np.array(fixed + [x for a, _ in S.values() for x in a]); w = np.array([1.] * len(fixed) + [n / len(a) for a, n in S.values() for _ in a])
        return A.wmed(v, w), float(100 * w[v > FAR].sum() / w.sum())
    rng = np.random.default_rng(561); bs = np.array([stat({g: (list(rng.choice(a, len(a))), n) for g, (a, n) in samples.items()}) for _ in range(10000)])
    q = np.percentile(bs, [2.5, 97.5], 0); e = stat(samples)
    return dict(median_m=[round(x) for x in (e[0], *q[:, 0])], over_600_pct=[round(x, 1) for x in (e[1], *q[:, 1])], stand_for_themselves=len(fixed), shown_not_scored=lost, samples={g: [len(a), n] for g, (a, n) in samples.items()})

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    d, ann, _ = setup(); P = json.loads((W / "points.json").read_text()); g = member(d)
    assert all(P["sheets"].get(s, {}).get("done") for s in queue(P)), "the sitting is not over"
    rows = [dict(sheet=s, name=d["names"][s], group=g[s], points=len(v["pairs"]), each=[round(float(x)) for x in misses(ann[s], v["pairs"])], miss=round(float(np.median(misses(ann[s], v["pairs"]))), 1))
            for s, v in P["sheets"].items() if len(v["pairs"]) >= 2]
    left = [s for s, v in P["sheets"].items() if len(v["pairs"]) < 2]
    by = {k: summary([r for r in rows if r["group"] == k], sum(g[s] == k for s in left)) for k in N}
    op = summary([r for r in rows if "operator" in r["group"]], sum("operator" in g[s] for s in left))
    op["verdict"] = "no verdict: fewer than 17 sheets" if op["scored"] < 17 else "pass" if op["median_m"] <= 300 and op["interval_m"][1] <= 400 and op["over_600"] <= .2 * op["scored"] else "fail"
    rep = []
    for r in P["repeat_done"]:
        a = P["sheets"][r["of"][0]]["pairs"][r["of"][1]]["modern"]; rep.append(round(float(B.metres(np.array([[a[1], a[0]]]), *r["modern"])[0])))
    j = dict(operator=op, by_group=by, repeats_m=rep, void=sum(x > 500 for x in rep) > 1, left=[d["names"][s] for s in left], rows=rows)
    j["editions_development"] = {ed: edition(ed, rows, d) for ed in ("1st", "2nd")}
    out.write_text(json.dumps(j, indent=1, ensure_ascii=False)); print(json.dumps({k: v for k, v in j.items() if k != "rows"}, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    c = sys.argv[1]
    if c in ("draw", "estimate", "score"): globals()[c]()
    else:
        if c == "fetch":                       # IPv6 to the tile host hangs (13 Dec): IPv4 only
            import socket
            _g = socket.getaddrinfo
            def _v4(*a, **k):
                k["family"] = socket.AF_INET
                if len(a) > 2: a = a[:2] + a[3:]
                return _g(*a, **k)
            socket.getaddrinfo = _v4
        setup()
        if c == "fetch": B.queue = lambda P=None: queue(B.load_points())       # a spare is fetched once a left sheet calls for it
        {"fetch": B.fetch, "serve": B.serve}[c]()
