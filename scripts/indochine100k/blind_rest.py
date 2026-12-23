"""The last sheets the machine does not clear, all of them (rule: docs/research/blind-rest.md). Environment, page and set-up of blind_spread.py.
  python3 scripts/indochine100k/blind_rest.py draw | estimate | fetch (with VMA_TILES_R2=1) | serve (http://127.0.0.1:8846) | score (once)"""
import json, random
import blind_spread as S
import numpy as np
C, T, M, B, P_, CMD = S.C, S.T, S.M, S.B, S.P_, S.CMD
C.W = T.W = M.W = S.W = W = M.ROOT / "blind-rest"; M.SEED, M.PORT, M.EVERY, M.REPEATS = "rest1", 8846, 7, 5

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"; o = json.loads((M.ROOT / "blind-spread/draw.json").read_text()); ids = o["reserve"]; assert len(ids) == 37
    seen = {s for f in (*T.SHOWN, "blind-targeted", "blind-survey", "blind-cleared", "blind-spread") for s in json.loads((M.ROOT / f / "points.json").read_text())["sheets"]}; assert not seen & set(ids)
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!points.json\n!score.json\n!.gitignore\n"); pick = lambda k: {s: o[k][s] for s in ids}
    out.write_text(json.dumps(dict(seed="rest1", pool=37, groups={f"{e} rest": [s for s in ids if P_.ed[s] == e] for e in ("1st", "2nd")}, reserve_by={}, reserve=[], order=random.Random("rest1:order").sample(ids, 37), near={s: [] for s in ids}, names=pick("names"), edge=pick("edge"), machine=pick("machine")), indent=1, ensure_ascii=False))
    print("drawn 37", C.Counter(o["machine"][s] for s in ids), C.Counter(o["edge"][s] for s in ids))

if __name__ == "__main__":
    if CMD == "draw": draw()
    elif CMD == "score": S.score()
    elif CMD == "estimate": C.setup(); T.estimate()
    else:
        if CMD == "fetch":
            import socket, urllib3.util.connection as u; u.HAS_IPV6 = False; u.allowed_gai_family = lambda: socket.AF_INET
        C.setup(); {"fetch": B.fetch, "serve": B.serve}[CMD]()
