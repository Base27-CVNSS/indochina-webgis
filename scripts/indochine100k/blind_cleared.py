"""Blind click test of sheets the machine clears (rule: docs/research/blind-test-cleared.md). Page and clicks are blind_harm_325's, set-up blind_targeted's.
  export VMA_MAIN=~/Work/Projects/vma-fresh-run/main PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement:docs/paper-placement/journal
  python3 scripts/indochine100k/blind_cleared.py pool | draw | estimate
  VMA_TILES_R2=1 python3 scripts/indochine100k/blind_cleared.py fetch     (half-size pictures, tiles host only)
  python3 scripts/indochine100k/blind_cleared.py serve                    (http://127.0.0.1:8842)
  python3 scripts/indochine100k/blind_cleared.py score                    (once, when the sitting is over; before any side-by-side look)"""
import contextlib, copy, io, json, random, sys
from collections import Counter
CMD = sys.argv[1]; sys.argv = ["x", "none"]
with contextlib.redirect_stdout(io.StringIO()): import results_numbers as P_          # positions of the paper's run
import numpy as np
from scipy.spatial import cKDTree
import blind_targeted as T
A, M, B, RT = T.A, T.M, T.B, T.RT; T.W = M.W = M.ROOT / "blind-cleared"; M.SEED, M.PORT, M.EVERY, M.REPEATS = "cleared1", 8842, 7, 8
B.DEM = M.REPO.parent / "vietnam-map-archive/work/indochine-100k/dem-glo30"
W, DRAWN, SPARES, MOVED = T.W, 60, 8, 100

def triage(ed):
    """The rule of error-map-2.md, unchanged: rivers and hills every 6 km; a reading counts when two others within 9 km lie within 500 m of it."""
    got = json.loads((M.ROOT / "river-check/bend" / ("offsets.json" if ed == "2nd" else "offsets-1st.json")).read_text()); at, v, own = [], [], []
    for s, o in got.items():
        for q in o:
            for w in ("rivers", "hills"):
                if q[w]: at.append(q["at"]); v.append(q[w]); own.append(s)
    at, v, own = np.array(at), np.array(v), np.array(own); d = np.hypot(*v.T); out = {}
    sup = np.array([(np.hypot(*(v[n] - v[i]).T) <= 500).sum() - 1 >= 2 for i, n in enumerate(cKDTree(at).query_ball_point(at, 9000))])
    for s in got:
        m = own == s; k = m & sup; S = float(np.median(d[k])) if k.sum() >= 3 else None
        out[s] = "person" if S is None else "cleared" if S <= 300 and k.sum() >= .5 * m.sum() else "flagged" if S > 600 else "person"
    return out

def placed(ed, s):
    """The live annotation with the run's own points."""
    a = copy.deepcopy(A.L[ed]["ann"][s]); b = a["items"][0]["body"]; b["transformation"] = {"type": "thinPlateSpline"}
    b["features"] = [{"type": "Feature", "properties": {"resourceCoords": list(x["pixel"])}, "geometry": {"type": "Point", "coordinates": list(x["lonlat"])}} for x in P_.points[s]]; return a

def moved(ed, s):
    """Metres between the position the readings were made on and the run's, at most over the sheet's points."""
    px = np.array([x["pixel"] for x in P_.points[s]], float); return float(np.hypot(*(RT.bonne(B.warp(A.L[ed]["ann"][s])(px)) - RT.bonne(np.array([x["lonlat"] for x in P_.points[s]], float))).T).max())

def pool():
    t = {(ed, s): c for ed in ("1st", "2nd") for s, c in triage(ed).items()}; print("triage", Counter((ed, c) for (ed, _), c in t.items()))
    shown = {s for f in (*T.SHOWN, "blind-targeted", "blind-survey") for s in json.loads((M.ROOT / f / "points.json").read_text())["sheets"]}; used = M.clicked()
    clear = [k for k, c in t.items() if c == "cleared"]; fresh = [k for k in clear if k[1] not in shown and k[1] not in used]; ok = sorted(k for k in fresh if moved(*k) <= MOVED)
    print("cleared", len(clear), "| never shown or clicked", len(fresh), "| and not moved since by over 100 m", len(ok), Counter((ed, P_.edge[s]) for ed, s in ok)); return ok

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    ok = pool(); x = random.Random("cleared1:draw").sample(ok, DRAWN + SPARES); order, spare = x[:DRAWN], x[DRAWN:]
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!points.json\n!score.json\n!.gitignore\n")
    by = lambda q: {f"{ed} cleared": [s for e, s in q if e == ed] for ed in ("1st", "2nd")}
    out.write_text(json.dumps(dict(seed="cleared1", pool=len(ok), groups=by(order), reserve_by=by(spare), reserve=[s for _, s in spare], order=[s for _, s in order], names={s: A.pub[e, s] for e, s in x}, edge={s: P_.edge[s] for _, s in x}), indent=1, ensure_ascii=False))
    print("drawn", len(order), Counter((e, P_.edge[s]) for e, s in order), "spares", len(spare))

def setup():
    d, _, sizes = T.setup(); g = T.member(d); ann = {s: placed(g[s][:3], s) for s in d["order"] + d["reserve"]}
    B.published = lambda s: ann[s]; B.enough = lambda s, p: len(p) == 2 and len({bool(m > T.FAR) for m in T.misses(ann[s], p)}) == 1; return d, ann, sizes

def queue(points=None):
    """The drawn order, then one spare for each sheet left with fewer than 2 points."""
    d = json.loads((W / "draw.json").read_text()); q = list(d["order"]); used = i = 0
    while points and i < len(q):
        v = points["sheets"].get(q[i], {})
        if v.get("done") and len(v["pairs"]) < 2 and used < len(d["reserve"]): q.append(d["reserve"][used]); used += 1
        i += 1
    return q
T.queue = queue

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    d, ann, _ = setup(); P = json.loads((W / "points.json").read_text()); assert all(P["sheets"].get(s, {}).get("done") for s in queue(P)), "the sitting is not over"
    rows = [dict(sheet=s, name=d["names"][s], edge=d["edge"][s], each=(e := [round(float(x)) for x in T.misses(ann[s], v["pairs"])]), miss=round(float(np.median(e)))) for s, v in P["sheets"].items() if len(v["pairs"]) >= 2]
    left = [s for s, v in P["sheets"].items() if len(v["pairs"]) < 2]; rep = []
    for r in P["repeat_done"]:
        a = P["sheets"][r["of"][0]]["pairs"][r["of"][1]]["modern"]; rep.append(round(float(B.metres(np.array([[a[1], a[0]]]), *r["modern"])[0])))
    far = [r for r in rows if r["miss"] > T.FAR]; void = sum(x > 500 for x in rep) > 2
    j = dict(as_clicked=T.summary(rows, len(left)), repeats_m=rep, void=void, to_look_at=[(r["name"], r["each"]) for r in far], left=[d["names"][s] for s in left], verdict="void" if void else "no verdict: fewer than 50 sheets" if len(rows) < 50 else "pass" if not far else "wait for the look", rows=rows)
    out.write_text(json.dumps(j, indent=1, ensure_ascii=False)); print(json.dumps({a: b for a, b in j.items() if a != "rows"}, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    if CMD in ("pool", "draw", "score"): globals()[CMD]()
    elif CMD == "estimate": setup(); T.estimate()
    else:
        if CMD == "fetch":                     # IPv6 to the tile host hangs: IPv4 only
            import socket, urllib3.util.connection as u; u.HAS_IPV6 = False; u.allowed_gai_family = lambda: socket.AF_INET
        setup(); {"fetch": B.fetch, "serve": B.serve}[CMD]()
