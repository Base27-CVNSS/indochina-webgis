"""A spread sample of the sheets the machine does not clear, then the neighbours of bad ones (rule: docs/research/blind-sample-spread.md).
Same environment as blind_cleared.py, whose readings, positions and page set-up it uses.
  python3 scripts/indochine100k/blind_spread.py draw | estimate | fetch (with VMA_TILES_R2=1) | serve (http://127.0.0.1:8844) | score (once)"""
import json, random, sys
from functools import lru_cache
import blind_cleared as C
import numpy as np
CMD = C.CMD; T, M, B, P_ = C.T, C.M, C.B, C.P_
C.W = T.W = M.W = W = M.ROOT / "blind-spread"; M.SEED, M.PORT, M.EVERY, M.REPEATS = "spread1", 8844, 5, 5
N, NEAR = 24, 60000
at = lambda s: C.RT.bonne(np.array([x["lonlat"] for x in P_.points[s]], float)).mean(0)

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"; t = {s: c for e in ("1st", "2nd") for s, c in C.triage(e).items()}
    shown = {s for f in (*T.SHOWN, "blind-targeted", "blind-survey", "blind-cleared") for s in json.loads((M.ROOT / f / "points.json").read_text())["sheets"]}
    rest = [s for s in P_.edge if t.get(s, "no reading") != "cleared"]; pool = [s for s in rest if s not in shown]; lat = {s: float(np.mean([x["lonlat"][1] for x in P_.points[s]])) for s in pool}; lon = {s: float(np.mean([x["lonlat"][0] for x in P_.points[s]])) for s in pool}
    band = lambda s: int(np.searchsorted([13, 16, 20], lat[s])); key = lambda s: (t.get(s, "no reading"), P_.edge[s], band(s), lon[s] if band(s) % 2 else -lon[s], s)
    x = sorted(pool, key=key); k = len(x) / N; u = random.Random("spread1:draw").random() * k; take = [x[int(u + i * k)] for i in range(N)]; assert len(set(take)) == N
    order = random.Random("spread1:order").sample(take, N); xy = {s: at(s) for s in pool}
    near = {s: [q for _, q in sorted((float(np.hypot(*(xy[s] - xy[q]))), q) for q in pool) if q != s and P_.ed[q] == P_.ed[s] and np.hypot(*(xy[s] - xy[q])) < NEAR] for s in pool}
    more = [s for s in x if s not in take]; by = lambda v: {f"{e} spread": [s for s in v if P_.ed[s] == e] for e in ("1st", "2nd")}
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!points.json\n!score.json\n!.gitignore\n")
    out.write_text(json.dumps(dict(seed="spread1", pool=len(pool), tried_before=[P_.name[s] for s in rest if s in shown and s not in seen_ok(shown)], groups=by(take), reserve_by=by(more), reserve=more, order=order, near=near,
                                   names={s: P_.name[s] for s in pool}, edge={s: P_.edge[s] for s in pool}, machine={s: t.get(s, "no reading") for s in pool}), indent=1, ensure_ascii=False))
    n = lambda f: dict(C.Counter(f(s) for s in take)); print("pool", len(pool), "drawn", len(take), n(lambda s: t.get(s, "no reading")), n(lambda s: P_.edge[s]), "by latitude band", n(band), "| neighbours in the pool of the drawn", len({q for s in take for q in near[s]} - set(take)))

def seen_ok(shown):
    """Sheets with two blind points or more."""
    n = C.Counter()
    for f in (*T.SHOWN, "blind-targeted", "blind-survey", "blind-cleared"):
        for s, v in json.loads((M.ROOT / f / "points.json").read_text())["sheets"].items(): n[s] += len(v["pairs"])
    return {s for s in shown if n[s] >= 2}

@lru_cache(None)
def ann(s): return C.placed(P_.ed[s], s)
def bad(s, v): return len(v["pairs"]) >= 2 and float(np.median(T.misses(ann(s), v["pairs"]))) > T.FAR

def queue(points=None):
    """The 24, then the pool's neighbours of every bad sheet, nearest first, and theirs in turn."""
    d = json.loads((W / "draw.json").read_text()); q = list(d["order"]); S = (points or {}).get("sheets", {})
    if points and all(S.get(s, {}).get("done") for s in q):
        i = 0
        while i < len(q):
            if S.get(q[i], {}).get("done") and bad(q[i], S[q[i]]): q += [x for x in d["near"][q[i]] if x not in q]
            i += 1
    return q
T.queue = queue

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"; d, A, _ = C.setup(); P = json.loads((W / "points.json").read_text()); Q = queue(P); assert all(P["sheets"].get(s, {}).get("done") for s in Q), "the sitting is not over"
    rows = [dict(sheet=s, name=d["names"][s], edge=d["edge"][s], machine=d["machine"][s], drawn=s in d["order"], each=(e := [round(float(x)) for x in T.misses(A[s], P["sheets"][s]["pairs"])]), miss=round(float(np.median(e)))) for s in Q if len(P["sheets"][s]["pairs"]) >= 2]
    left = [s for s in Q if len(P["sheets"][s]["pairs"]) < 2]; rep = [round(float(B.metres(np.array([[(a := P["sheets"][r["of"][0]]["pairs"][r["of"][1]]["modern"])[1], a[0]]]), *r["modern"])[0])) for r in P["repeat_done"]]
    j = dict(void=sum(x > 500 for x in rep) > 1, repeats_m=rep, drawn=T.summary([r for r in rows if r["drawn"]], sum(s in d["order"] for s in left)), neighbours=T.summary([r for r in rows if not r["drawn"]], sum(s not in d["order"] for s in left)),
             left=[d["names"][s] for s in left], over=[(r["name"], r["machine"], r["edge"], "drawn" if r["drawn"] else "neighbour", r["each"]) for r in rows if r["miss"] > T.FAR], not_measured=[d["names"][s] for s in d["names"] if s not in {r["sheet"] for r in rows}], rows=rows)
    out.write_text(json.dumps(j, indent=1, ensure_ascii=False)); print(json.dumps({a: b for a, b in j.items() if a != "rows"}, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    if CMD in ("draw", "score"): globals()[CMD]()
    elif CMD == "estimate": C.setup(); T.estimate()
    else:
        if CMD == "fetch":
            import socket, urllib3.util.connection as u; u.HAS_IPV6 = False; u.allowed_gai_family = lambda: socket.AF_INET
        C.setup()
        if CMD == "fetch": d = json.loads((W / "draw.json").read_text()); B.queue = lambda P=None: d["order"] + sorted({q for s in d["order"] for q in d["near"][s]} - set(d["order"]))
        {"fetch": B.fetch, "serve": B.serve}[CMD]()
