"""Sitting 2 on the 25 sheets left: the two-map look (rule: docs/research/left-25-help.md; page: look_pair.py).

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/placement TRAIN_PYTHON scripts/placement/left_look.py draw | page | take"""

import json, random, sys
from http.server import ThreadingHTTPServer
from PIL import Image
import look_place as L
import look_pair as P
from look_place import H, W, cut, modules, rd, share, store
from vma_place.paths import REPO

RUNS = REPO / "work/placement/runs"; A = REPO / "work/placement/answers/left-25-look"
L.PICS, L.DRAW, L.ANSWERS, P.KEY = A / "pictures", A / "draw.json", A / "answers.json", A / "key.json"
store.ROOT, store.UNDER = RUNS / "modules-2026-12-21-a/helped", RUNS / "modules-2026-12-21-a/results"      # clicked corners where there are some
DECIDED = RUNS / "modules-2026-12-21-b/results"; SEED, PORT = 20261231, 8851
ASK = [("Phu - Diên (W)", "1st"), ("Cao - Bang (W)", "1st"), ("Cao -Bang (E)", "1st"), ("Tourane (E)", "1st"), ("Kralanh (W)", "1st"),
       ("Siem Réap (E)", "2nd"), ("Phu Diên Châu (W)", "2nd"), ("Tourane (W)", "1st")]


def frame_of(v):
    a = v["answer"] or {}; f = a.get("frame") or a.get("nearest") or (a.get("claims") or [{}])[0].get("frame")
    return f.get("frame") if isinstance(f, dict) else f


def draw():
    assert not L.DRAW.exists(), "the draw is made once"
    cut.tools(); rng = random.Random(SEED); names = rd(L.INPUT / "sheet-names.json")["names"]; placed, ed = {}, {}
    for e in ("1st", "2nd"):
        for i in modules.sheets(modules.edition(e), None):
            r = rd(DECIDED / e / "verdict" / f"{i}.json"); ed[i] = e
            if not r["declined"]: placed[i] = frame_of(r)
    sheet = lambda n, e: next(i for i, m in names.items() if m == n and ed.get(i) == e)
    used = {q["sheet"] for f in ("looks-2026-12-21/key.json", "looks-2026-12-21-b/key.json") for q in rd(REPO / "work/placement/answers" / f)}
    over = lambda f: sorted((j for j, g in placed.items() if ed[j] == "2nd" and share(f, g) > .02), key=lambda j: share(f, placed[j]))
    full = lambda f: sum(max(0, min(f[1], g[1]) - max(f[0], g[0])) * max(0, min(f[3], g[3]) - max(f[2], g[2])) for g in (placed[j] for j in over(f))) / ((f[1] - f[0]) * (f[3] - f[2]))
    Q = []
    for n, e in ASK:
        i = sheet(n, e); f = frame_of(rd(DECIDED / e / "verdict" / f"{i}.json")) or frame_of(rd(store.ROOT / e / "verdict" / f"{i}.json")); Q.append({"sheet": i, "edition": e, "trap": False, "shown": f, "right": [j for j in over(f) if j != i]})
    pool = sorted(i for i, f in placed.items() if ed[i] == "1st" and i not in used and f[1] - f[0] == W and f[3] - f[2] == H and not P.source("1st", i)[3]); rng.shuffle(pool); n = 0
    for i in pool:
        if n == 8: break
        x, y = rng.choice([(-W, 0), (W, 0), (0, -H), (0, H)]); f = [placed[i][0] + x, placed[i][1] + x, placed[i][2] + y, placed[i][3] + y]; relief = n >= 6; right = [] if relief else over(f)
        if full(f) < .95 or any(P.source("2nd", j)[3] for j in right): continue
        Q.append({"sheet": i, "edition": "1st", "trap": True, "shown": f, "right": right}); n += 1
    assert n == 8; rng.shuffle(Q)
    need = {(q["edition"], q["sheet"]) for q in Q} | {("2nd", j) for q in Q for j in q["right"]}; tiles = sum(P.source(e, i)[3] for e, i in need); print(len(need), "sheets,", tiles, "tiles not saved")
    if tiles > cut.left: sys.exit(f"to fetch them: VMA_DOWNLOAD={tiles}")
    L.PICS.mkdir(parents=True); sizes = []
    for n, q in enumerate(Q):
        q["n"], q["name"], f = n, names[q["sheet"]], q["shown"]
        left, _ = P.on_grid(q["edition"], q["sheet"], f, f)
        if q["right"]:
            right = Image.new("RGB", left.size, (205, 205, 205))
            for j in q["right"]: right.paste(*(lambda p: (p[0], (0, 0), p[1]))(P.on_grid("2nd", j, placed[j], f)))
        else: right = L.ground_picture(f, L.rivers([f])).resize(left.size, Image.LANCZOS)
        left.save(L.PICS / f"{n}-0.jpg", quality=85); right.save(L.PICS / f"{n}-1.jpg", quality=85); sizes.append(left.size); q["right_names"] = [names[j] for j in q["right"]]
    P.KEY.write_text(json.dumps(Q, indent=1, ensure_ascii=False)); L.DRAW.write_text(json.dumps({"questions": len(Q), "sizes": sizes})); print(len(Q), "questions")


if __name__ == "__main__":
    if sys.argv[1] == "page": print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), P.Page).serve_forever()
    else: {"draw": draw, "take": P.take}[sys.argv[1]]()
