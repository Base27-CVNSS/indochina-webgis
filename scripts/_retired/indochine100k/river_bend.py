"""One smooth correction field from rivers for the whole 2nd edition (rule: docs/research/river-bend.md). Local data only.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/river_bend.py offsets | score
Run from the vma-indochine root. Nothing is moved on the site."""
import json, sys, warnings
from multiprocessing import get_context
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import river_sweep as RS, accuracy_all as AA
import click_referee as CR

warnings.filterwarnings("ignore"); RC, RT, B, CELL, R, HALF = CR.RC, CR.RT, CR.B, CR.CELL, CR.R, CR.HALF
OUT = RC.W / "bend"; G = {}; SIG, PULL, STEP = 4000.0, .3, 6000.0
SIDS = [s for e, s in AA.pub if e == "2nd"]

def one(sid):
    L, lines, box, pics = G["data"]
    if sid not in pics: return sid, []
    ann = L["2nd"]["ann"][sid]; blue, inside, origin = RC.on_ground(ann, pics[sid]); (x0, y1), (ny, nx) = origin, blue.shape
    fine = np.where(inside, np.clip(blue - ndi.gaussian_filter(blue, 2), 0, None), 0).astype(np.float32)
    ref = ndi.gaussian_filter(RC.draw_lines(lines, box, origin, blue.shape), 4); f, dog = CR.hills(ann, pics[sid], origin, blue.shape); out = []
    k = STEP / CELL; n_y, n_x = int(ny // k), int(nx // k)
    for cy in (np.arange(n_y) + .5) * ny / n_y:
        for cx in (np.arange(n_x) + .5) * nx / n_x:
            cy_, cx_ = int(cy), int(cx)
            if not inside[cy_, cx_]: continue
            ys, xs = slice(max(0, cy_ - HALF), min(ny, cy_ + HALF)), slice(max(0, cx_ - HALF), min(nx, cx_ + HALF)); S = (slice(ys.start, ys.stop + 2 * R), slice(xs.start, xs.stop + 2 * R)); m = inside[ys, xs]
            wet = (fine[ys, xs] > .03).sum() >= 300 and (ref[S] > .02).sum() >= 1500
            out.append(dict(at=[float(x0 + cx_ * CELL), float(y1 - cy_ * CELL)], rivers=CR.match(fine[ys, xs], m, ref[S]) if wet else None, hills=CR.match(f[ys, xs], m, dog[S])))
    return sid, out

def offsets():
    OUT.mkdir(exist_ok=True); f = OUT / "offsets.json"; assert not f.exists(); G["data"] = RS.load(); got = {}
    with get_context("fork").Pool(4) as pool:
        for n, (sid, o) in enumerate(pool.imap_unordered(one, SIDS), 1):
            got[sid] = o
            if n % 20 == 0: print(n, "of", len(SIDS), flush=True)
    f.write_text(json.dumps(got)); print("squares", sum(map(len, got.values())), "rivers", sum(q["rivers"] is not None for o in got.values() for q in o))

def field():
    got = json.loads((OUT / "offsets.json").read_text()); at, v, riv = [], [], []
    for o in got.values():
        for q in o:
            for w in ("rivers", "hills"):
                if q[w]: at.append(q["at"]); v.append(q[w]); riv.append(w == "rivers")
    at, v, riv = np.array(at), np.array(v), np.array(riv); T = cKDTree(at)
    keep = np.array([r and (np.hypot(*(v[n] - v[i]).T) <= 500).sum() - 1 >= 2 for i, (r, n) in enumerate(zip(riv, T.query_ball_point(at, 9000)))])
    at, v = at[keep], v[keep]; T = cKDTree(at)
    def F(p):
        p = np.atleast_2d(p); out = np.zeros((len(p), 2))
        for i, n in enumerate(T.query_ball_point(p, 3 * SIG)):
            if n: w = np.exp(-((at[n] - p[i]) ** 2).sum(1) / 2 / SIG ** 2); out[i] = w @ v[n] / (w.sum() + PULL)
        t = np.clip((np.hypot(*out.T) - 300) / 300, 0, 1); return out * (t * t * (3 - 2 * t))[:, None]
    return F, int(keep.sum()), int(riv.sum()), got

def score():
    f = OUT / "score.json"; assert not f.exists(), "scored once"; F, kept, total, got = field(); P = []
    for folder in CR.FOLDERS:
        for sid, s in json.loads((CR.M.ROOT / folder / "points.json").read_text())["sheets"].items():
            if ("2nd", sid) not in AA.pub: continue
            for p in s["pairs"]:
                o = RT.bonne(B.warp(AA.L["2nd"]["ann"][sid])(np.array([p["pixel"]], float)))[0]; e = o - RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]; c = F(o)[0]
                P.append(dict(sheet=sid, folder=folder, key=(sid, *[round(float(x)) for x in e]), now=float(np.hypot(*e)), bent=float(np.hypot(*(e - c))), move=[round(float(x)) for x in c]))
    def table(P):
        by = {}
        for p in P: by.setdefault(p["sheet"], []).append(p)
        S = [dict(name=AA.pub[("2nd", s)], group=AA.group("2nd", s), now=round(float(np.median([p["now"] for p in x]))), bent=round(float(np.median([p["bent"] for p in x]))), points=[(round(p["now"]), round(p["bent"])) for p in x]) for s, x in by.items() if len(x) > 1]
        bad, good = [s for s in S if s["now"] > 600], [s for s in S if s["now"] <= 300]; med = lambda x, k: float(np.median([s[k] for s in x])) if x else None
        return S, dict(sheets=len(S), all_now=med(S, "now"), all_bent=med(S, "bent"), over600_now=len(bad), over600_bent=sum(s["bent"] > 600 for s in S), bad=len(bad), bad_now=med(bad, "now"), bad_bent=med(bad, "bent"), bad_fixed=sum(s["bent"] <= 600 for s in bad),
                       good=len(good), good_worse_100=sum(s["bent"] - s["now"] > 100 for s in good), good_over_600=sum(s["bent"] > 600 for s in good))
    S, r = table(P); gone = AA.wrong | AA.opened
    area, moved = [], {}
    for sid, o in got.items():
        if not o: continue
        a = np.array([q["at"] for q in o]); h = 500.0; J = [(F(a + d) - F(a - d)) / (2 * h) for d in ([h, 0], [0, h])]
        area += list((1 - J[0][:, 0]) * (1 - J[1][:, 1]) - J[0][:, 1] * J[1][:, 0]); moved[sid] = float((np.hypot(*F(a).T) > 0).mean())
    area = np.array(area); ok = float(((area > .5) & (area < 2)).mean())
    marks = dict(A=r["bad_bent"] <= .5 * r["bad_now"], B=r["bad_fixed"] >= .5 * r["bad"], C=r["good_worse_100"] <= .05 * r["good"] and r["good_over_600"] == 0, D=ok >= .99)
    warned = [s for s in moved if AA.lab[s]["label"] == "position warning"]
    res = dict(river_offsets=total, kept=kept, clicks=r, without_doubted=table([p for p in P if p["key"] not in gone])[1], random_samples=table([p for p in P if p["folder"] in ("blind-561", "blind-print")])[1], area_ok=round(ok, 4),
               sheets_changed_anywhere=sum(m > 0 for m in moved.values()), sheets_changed_over_half=sum(m > .5 for m in moved.values()), warned=len(warned), warned_untouched=sum(moved[s] == 0 for s in warned), marks={k: bool(v) for k, v in marks.items()}, verdict="pass" if all(marks.values()) else "fail")
    f.write_text(json.dumps(dict(result=res, sheets=S), indent=1, ensure_ascii=False)); print(json.dumps(res, indent=1))
    for s in sorted(S, key=lambda s: -s["now"]):
        if s["now"] > 600 or s["bent"] - s["now"] > 100: print(s["name"], s["group"], s["now"], "->", s["bent"], s["points"])

if __name__ == "__main__": {"offsets": offsets, "score": score}[sys.argv[1]]()
