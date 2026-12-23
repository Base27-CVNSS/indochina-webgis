"""Placing by automatic matching (rule: docs/research/auto-match.md). Saved tiles only.

    prep, score:  VMA_MAIN=... PYTHONPATH=work/placement:scripts/placement TRAIN_PYTHON scripts/placement/auto_match.py prep | score
    match:        work/placement/.venv-match/bin/python scripts/placement/auto_match.py match tune|test|left"""

import json, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]; A = HERE / "work/placement/answers/auto-match"; KEY, KEY2, PICS = A / "key.json", A / "key-2.json", A / "pictures"
PX, MARGIN, SEED = 32, 25.0, 20261234
rd = lambda p: json.loads(Path(p).read_text())
SET = {"m_per_px": 8.47, "scale_tol": 0.10, "ratio": 0.8, "ransac_px": 3.0, "min_inliers": 30, "min_spread": 0.4, "max_median_m": 60.0, "features": 40000}


def overlap(f, g):
    return max(0, min(f[1], g[1]) - max(f[0], g[0])) * max(0, min(f[3], g[3]) - max(f[2], g[2])) / ((f[1] - f[0]) * (f[3] - f[2]))


def prep(second=False):
    import numpy as np
    from PIL import Image
    import by_hand as B
    import look_pair as P
    P.PX = PX; B.cut.tools(); assert not (KEY2 if second else KEY).exists(), "prepared once"
    placed, ed = {}, {}
    for e in ("1st", "2nd"):
        for i in B.modules.sheets(B.modules.edition(e), None):
            ed[i] = e; v = B.verdict(e, i)
            if not v["declined"]: placed[i] = B.frame_of(v)
    asked = set()
    for k in (HERE / "work/placement/answers").glob("*/key.json"):
        asked |= {q["sheet"] for q in rd(k) if isinstance(q, dict) and "sheet" in q}
    asked |= {l.split("\t")[0] for l in (B.RUNS / "modules-2026-12-21-a/with-help.tsv").read_text().splitlines()[1:]}
    twin = {i: max((overlap(f, g), j) for j, g in placed.items() if ed[j] != ed[i]) for i, f in placed.items()}
    pool = sorted(i for i in placed if i not in asked and twin[i][0] >= 0.8); rng = random.Random(SEED); rng.shuffle(pool)
    cells = {e: rd(HERE / f"work/placement/inputs/catalogue-cells-{e}.json")["cells"] for e in ("1st", "2nd")}; titles = rd(HERE / "work/placement/inputs/title-places.json")["places"]
    left = [q for q in rd(HERE / "work/placement/answers/by-hand-20/key.json") if not q["control"]]
    if second:
        used = {q["sheet"] for q in rd(KEY)}; pool = sorted(i for i in pool if i not in used); random.Random(SEED + 1).shuffle(pool)
        whole = lambda i: not sum(not f.exists() for _, f in B.cut.tile_files(i, [0, 0, *B.scan(ed[i], i)[:2]], B.scan(ed[i], i)[2]))
        Q = [{"sheet": i, "edition": ed[i], "role": "test2"} for i in [i for i in pool if whole(i)][:30]]
    else: Q = [{"sheet": i, "edition": ed[i], "role": "tune"} for i in pool[:10]] + [{"sheet": i, "edition": ed[i], "role": "test"} for i in pool[10:40]] + [{"sheet": q["sheet"], "edition": q["edition"], "role": "left"} for q in left]
    PICS.mkdir(parents=True, exist_ok=True)

    def ground(win, skip):
        W, H = round((win[1] - win[0]) * PX), round((win[3] - win[2]) * PX); out = Image.new("RGB", (W, H), (128, 128, 128)); cover = 0.0
        for j, f in placed.items():
            if j == skip or f[1] < win[0] or f[0] > win[1] or f[3] < win[2] or f[2] > win[3] or P.source(ed[j], j)[3]: continue
            im, mask = P.on_grid(ed[j], j, f, win); out.paste(im, (0, 0), mask); cover += overlap(f, win) * (f[1] - f[0]) * (f[3] - f[2]) / ((win[1] - win[0]) * (win[3] - win[2]))
        return out, round(cover, 2)

    for n, q in enumerate(Q):
        i, e = q["sheet"], q["edition"]; a, how = B.area(e, i, cells, titles); win = [a[0] - MARGIN, a[1] + MARGIN, a[2] - MARGIN, a[3] + MARGIN]
        w, h, lw = B.scan(e, i); s = B.cut.picture(i, B.cut.cut(i, {"m": ([0, 0, w, h], lw)})["m"]).convert("L"); s = s.resize((round(s.width / 2), round(s.height / 2)), Image.LANCZOS)
        s.save(PICS / f"{n}-s.jpg", quality=90); g, cover = ground(win, i); g.convert("L").save(PICS / f"{n}-g.jpg", quality=90)
        q.update(n=n, name=B.NAME[i], window=win, area_from=how, scan=[w, h], pic_scale=w / s.width, cover=cover)
        if q["role"] in ("test", "test2"):
            for dx in (100, -100):   # the rule's ground 100 km east; west when east holds under half placed ground
                pw = [win[0] + dx, win[1] + dx, win[2], win[3]]; pg, pc = ground(pw, i)
                if pc >= 0.5 or dx < 0: break
            pg.convert("L").save(PICS / f"{n}-p.jpg", quality=90); q.update(planted_window=pw, planted_cover=pc)
        print(n, q["role"], B.NAME[i], how, "cover", cover, q.get("planted_cover", ""), flush=True)
    (KEY2 if second else KEY).write_text(json.dumps(Q, indent=1, ensure_ascii=False)); print(len(Q), "prepared")


SCALE = [None]   # scan pixels per picture pixel of the sheet now matched; None = no scale check (first test)


def fit(s_path, g_path):
    import cv2, numpy as np
    s, g = cv2.imread(str(s_path), 0), cv2.imread(str(g_path), 0); sift = cv2.SIFT_create(nfeatures=SET["features"])
    ks, ds = sift.detectAndCompute(s, None); kg, dg = sift.detectAndCompute(g, None)
    if ds is None or dg is None or len(ks) < 3 or len(kg) < 3: return {"accepted": False, "inliers": 0}
    mm = cv2.FlannBasedMatcher({"algorithm": 1, "trees": 5}, {"checks": 64}).knnMatch(ds, dg, k=2)
    good = [m for m, n2 in (p for p in mm if len(p) == 2) if m.distance < SET["ratio"] * n2.distance]
    if len(good) < 3: return {"accepted": False, "inliers": 0, "matches": len(good)}
    a = np.float32([ks[m.queryIdx].pt for m in good]); b = np.float32([kg[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffine2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=SET["ransac_px"], maxIters=20000, confidence=0.999)
    if M is None: return {"accepted": False, "inliers": 0, "matches": len(good)}
    k = inl.ravel().astype(bool); ai, bi = a[k], b[k]; res = np.hypot(*(ai @ M[:, :2].T + M[:, 2] - bi).T) * 1000 / PX
    spread = [float(np.ptp(ai[:, 0]) / s.shape[1]), float(np.ptp(ai[:, 1]) / s.shape[0])] if len(ai) else [0, 0]
    r = {"affine": M.tolist(), "inliers": int(k.sum()), "matches": len(good), "spread": [round(x, 2) for x in spread], "median_m": round(float(np.median(res)), 1) if len(res) else None}
    scale_ok = True
    if SCALE[0]:   # metres per full-scan pixel, along both axes of the fit
        sv = np.linalg.svd(M[:, :2], compute_uv=False) * 1000 / PX / SCALE[0]; r["m_per_px"] = [round(float(x), 2) for x in sv]
        scale_ok = bool(all(abs(x / SET["m_per_px"] - 1) <= SET["scale_tol"] for x in sv))
    r["accepted"] = scale_ok and r["inliers"] >= SET["min_inliers"] and min(spread) >= SET["min_spread"] and r["median_m"] <= SET["max_median_m"]
    r["points"] = [[round(float(x), 1), round(float(y), 1), round(float(u), 1), round(float(v), 1)] for (x, y), (u, v) in zip(ai[::max(1, len(ai) // 60)], bi[::max(1, len(ai) // 60)])]
    return r


def match(role):
    out = A / f"match-{role}.json"; K = [q for q in rd(KEY2 if role == "test2" else KEY) if q["role"] == role]; res = {}
    if role in ("test", "test2"): assert not out.exists(), "the test is run once"
    for q in K:
        SCALE[0] = q["pic_scale"] if role == "test2" else None
        r = {"ground": fit(PICS / f"{q['n']}-s.jpg", PICS / f"{q['n']}-g.jpg")}
        if role in ("test", "test2"): r["planted"] = fit(PICS / f"{q['n']}-s.jpg", PICS / f"{q['n']}-p.jpg")
        res[q["n"]] = r; print(q["n"], q["name"], {k: (v["accepted"], v["inliers"], v.get("spread"), v.get("median_m")) for k, v in r.items()}, flush=True)
    out.write_text(json.dumps({"settings": SET, "results": res}, indent=1))


def to_km(q, M, px):
    """full-scan pixel -> km, through the fit"""
    import numpy as np
    x, y = np.asarray(px, float) / q["pic_scale"]; u, v = M[0][0] * x + M[0][1] * y + M[0][2], M[1][0] * x + M[1][1] * y + M[1][2]
    return q["window"][0] + u / PX, q["window"][3] - v / PX


def score(role):
    import numpy as np
    import by_hand as B
    K = {q["n"]: q for q in rd(KEY2 if role == "test2" else KEY)}; R = rd(A / f"match-{role}.json")["results"]; rows = []
    for n, r in R.items():
        q = K[int(n)]; g = r["ground"]; row = {"name": q["name"], "accepted": g["accepted"], "inliers": g["inliers"], "median_m": g.get("median_m"), "spread": g.get("spread")}
        if q["role"] != "left" and g.get("affine"):
            gc = B.verdict(q["edition"], q["sheet"])["answer"]["gcps"]
            row["off_m"] = round(max(1000 * float(np.hypot(*(np.array(to_km(q, g["affine"], c["pixel"])) - np.array(B.km_of(*c["lonlat"]))))) for c in gc), 1)
        row["right"] = g["accepted"] and row.get("off_m", 1e9) <= 150
        if "planted" in r: row["planted_accepted"] = r["planted"]["accepted"]
        rows.append(row)
    for row in rows: print(row)
    if role in ("test", "test2"):
        right = sum(r["right"] for r in rows); wrong = sum(r["accepted"] and not r["right"] for r in rows); pl = sum(r["planted_accepted"] for r in rows)
        verdict = "PASS" if right >= 27 and wrong <= 1 and pl <= 1 else "KILL" if right < 24 or wrong >= 3 or pl >= 3 else "FAIL"
        s = {"right": right, "of": len(rows), "accepted_wrong": wrong, "planted_accepted": pl, "verdict": verdict}; print(s)
        out = A / f"score-{role}.json"; assert not out.exists(); out.write_text(json.dumps({"summary": s, "rows": rows}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"prep": prep, "prep2": lambda: prep(True), "match": lambda: match(sys.argv[2]), "score": lambda: score(sys.argv[2])}[sys.argv[1]]()
