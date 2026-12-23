"""Offset between the editions on the same ground (plan: docs/research/review-r9-analyses.md, 2).
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/review_r9_editions.py"""
import json, sys
import numpy as np
import accuracy_all as A
RT, ROOT = A.RT, A.ROOT; REPO = ROOT.parents[1]; RUN = REPO / "work/placement/runs/indochine-100k/2026-12-15-corpus-j2"
res = {}
placed = {v["sheet"]: n for n, v in json.loads((RUN / "indochine-100k-2nd/routing.json").read_text())["placed"].items()}
# ---------- 2 editions ----------
import twin_check_325 as T
from PIL import Image
from scipy import ndimage as ndi
from matplotlib.path import Path as MP
def match(sid, s, M, rng=None, P_=10):
    f, ok = RT.place(s); meta = json.loads((T.SC1 / f"{sid}.json").read_text()); F1 = meta["f"]
    rgb = np.array(Image.open(T.SC1 / f"{sid}.png").convert("RGB")); H, W = rgb.shape[:2]; A1 = T.feats(rgb)
    inv = T.affine(f(np.array([[0, 0], [W * F1, 0], [0, H * F1], [W * F1, H * F1]], float)), [[0, 0], [W * F1, 0], [0, H * F1], [W * F1, H * F1]])
    r = s["rect"]; q = np.array([[*r[c], 1] for c in ("NW", "NE", "SE", "SW")]) @ inv / F1
    yy, xx = np.mgrid[0:H, 0:W]; inside = ndi.binary_erosion(MP(q).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(H, W), iterations=T.ERODE)
    ys, xs = np.mgrid[-P_:H + P_, -P_:W + P_]; g = f(np.c_[(xs.ravel() + .5) * F1, (ys.ravel() + .5) * F1]); pl = np.zeros(2) if rng is None else rng.uniform(-600, 600, 2); g = g + pl
    BB = T.sample(M, g[:, 0].reshape(xs.shape), g[:, 1].reshape(xs.shape)); J = f(np.array([[0, 0], [F1, 0], [0, F1]], float)); J = np.stack([J[1] - J[0], J[2] - J[0]])
    cx, cy = q.mean(0); out = {}
    for k, reg in (("whole", inside), *((f"q{i}{j}", inside & ((xx < cx) == (i == 0)) & ((yy < cy) == (j == 0))) for i in (0, 1) for j in (0, 1))):
        S = np.full((2 * P_ + 1,) * 2, np.nan)
        for dy in range(-P_, P_ + 1):
            for dx in range(-P_, P_ + 1):
                Bs = BB[:, P_ + dy:P_ + dy + H, P_ + dx:P_ + dx + W]; v = reg & ~np.isnan(Bs[0])
                if v.sum() >= .5 * reg.sum() and v.sum() > 300: S[dy + P_, dx + P_] = np.mean([T.ncc(A1[b][v], Bs[b][v]) for b in (0, 1)])
        if np.isnan(S).all(): out[k] = None; continue
        j, i = np.unravel_index(np.nanargmax(S), S.shape); m = S[j, i]; yy2, xx2 = np.mgrid[0:2 * P_ + 1, 0:2 * P_ + 1]; far = np.hypot(yy2 - j, xx2 - i) > 3
        if m < T_FLOOR or not (0 < i < 2 * P_ and 0 < j < 2 * P_) or np.isnan(S[j - 1:j + 2, i - 1:i + 2]).any() or np.nanmax(S[far]) >= .8 * m: out[k] = None; continue
        para = lambda a, b, c: .5 * (a - c) / (a - 2 * b + c); d = np.array([i - P_ + para(S[j, i - 1], m, S[j, i + 1]), j - P_ + para(S[j - 1, i], m, S[j + 1, i])])
        out[k] = (d @ J).round(1).tolist()            # 2nd-edition position of the same detail minus 1st-edition position, east / north m
    return out, pl
T_FLOOR = RT.TWIN_FLOOR; M = T.mosaic(); S1 = RT.sheets(); r1 = {v["sheet"] for v in json.loads((RUN / "indochine-100k-1st/routing.json").read_text())["placed"].values()}
RT.TYPED = json.loads(RT.TYPED_F.read_text())["sheets"]; RT.TYPED_ODD = json.loads(RT.TYPED_ODD_F.read_text())["sheets"]
L = json.loads((ROOT / "twins-325-561.json").read_text()); placed2 = set(placed.values()); rng = np.random.default_rng(9); got, rec = {}, []
todo = sorted(r1)
for n_, sid in enumerate(todo):
    print(n_, len(todo), flush=True)
    s = S1[sid]; v = L.get(s["name"], {})
    if not v.get("kind", "").startswith("same") or not (T.SC1 / f"{sid}.png").exists() or s["rect"] is None: continue
    o, _ = match(sid, s, M); got[s["name"]] = o
    if o["whole"]:
        o2, pl = match(sid, s, M, rng) if len(rec) < 60 else ({'whole': None}, None)
        if pl is None: continue
        rec.append(None if o2["whole"] is None else float(np.hypot(*(np.array(o2["whole"]) - np.array(o["whole"]) + pl))))
d = lambda ks: np.array([o[k] for o in got.values() for k in ks if o[k]], float)
def desc(x): h = np.hypot(*x.T); return dict(n=len(x), median_m=round(float(np.median(h))), p90_m=round(float(np.percentile(h, 90))), over_300=int((h > 300).sum()), median_east_north=np.median(x, 0).round().tolist())
ok = [x for x in rec if x is not None]; Q = ["q00", "q01", "q10", "q11"]
res["2_editions"] = dict(pairs=len(got), recovery=dict(tried=len(rec), answered=len(ok), median_m=round(float(np.median(ok)), 1), p90_m=round(float(np.percentile(ok, 90)), 1)), whole=desc(d(["whole"])), quarters=desc(d(Q)), quarters_tried=4 * len(got))
res["2_rows"] = got
(ROOT / "river-check/review-r9-editions.json").write_text(json.dumps(res, indent=1, ensure_ascii=False)); res.pop("2_rows"); print(json.dumps(res, indent=1, ensure_ascii=False))
