"""1st edition: rough corners from the small picture of the sheet, no published corner. Rule: docs/research/rough-corner-325.md.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/rough_corner_325.py dev     (rough step only, training sheets)
  <train venv>/python scripts/indochine100k/rough_corner_325.py net dev|test"""
import json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
D = Path("work/indochine-100k/corner-audit-325"); Q = 8                       # work at 8 full-size px per pixel
OUT = D / "rough.json"; CS = ("NW", "NE", "SE", "SW"); Image.MAX_IMAGE_PIXELS = None

def side(g, s, near=None, OUTER=.3, EDGE=.01):
    """Line of the thick border on one side: position a + b * t, working px; None if the stretches disagree."""
    a = {"left": g, "right": g[:, ::-1], "top": g.T, "bottom": g[::-1].T}[s]   # border is now a column near the left
    n, w = a.shape; lo, hi = int(w * EDGE), int(w * OUTER); P = []
    for u, v in ((.15, .3), (.3, .45), (.45, .6), (.6, .75), (.75, .88)):
        p = np.median(a[int(n * u):int(n * v)], 0); p = ndi.grey_closing(p, 9) - p  # narrow dark line against what lies beside it
        p[:lo] = 0; p = p[:hi]
        if near is not None: p = np.where(np.abs(np.arange(hi) - near((u + v) / 2 * n)) <= 25, p, 0)
        k = int(p.argmax())
        if p[k] < (8 if near is None else 4): continue
        i = slice(max(0, k - 1), min(hi, k + 2)); P.append(((u + v) / 2 * n, float((np.arange(w)[i] * p[i]).sum() / p[i].sum())))
    best = None
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            b = (P[j][1] - P[i][1]) / (P[j][0] - P[i][0])
            if abs(b) > .03: continue
            on = [q for q in P if abs(q[1] - P[i][1] - b * (q[0] - P[i][0])) < 1.5]
            if len(on) >= 3 and (best is None or len(on) > len(best)): best = on
    if best is None: return None
    t, x = np.array(best).T; b, c = np.polyfit(t, x, 1)
    return (c, b) if s in ("left", "top") else (w - 1 - c, -b)

INSET = 164.6 / Q                                                             # thick border to map corner; median of the training sheets
def rough(pic, full, half):
    """half: 'W', 'E' (cut on the inner side, no border there) or None (borders all round)."""
    im = Image.open(pic).convert("L"); w = round(full / Q); g = np.asarray(im.resize((w, round(im.height * w / im.width)), Image.BOX), float); W_ = g.shape[1]
    cut = {"W": "right", "E": "left"}.get(half); L = {}
    for s, d in (("left", 1), ("right", -1), ("top", 1), ("bottom", -1)):
        if s != cut: l = side(g, s); L[s] = None if l is None else (l[0] + d * INSET, l[1])
    if cut:
        o, t, b = L["right" if cut == "left" else "left"], L["top"], L["bottom"]
        if o is None or t is None or b is None: L[cut] = None
        else:
            wd = .75 * (b[0] + b[1] * W_ / 2 - t[0] - t[1] * W_ / 2); e = (o[0] + (wd if cut == "right" else -wd), o[1])     # a standard half is 37.5 by 50 km
            f = lambda y: e[0] + e[1] * y if cut == "left" else W_ - 1 - e[0] - e[1] * y
            l = side(g, cut, near=f); L[cut] = l if l is not None and abs(l[1] - o[1]) < .006 else e
    out = {}
    for c in CS:
        h, v = L["top" if c[0] == "N" else "bottom"], L["left" if c[1] == "W" else "right"]
        if h is None or v is None: continue
        y = (h[0] + h[1] * v[0]) / (1 - h[1] * v[1]); out[c] = [round((v[0] + v[1] * y + .5) * Q, 1), round((y + .5) * Q, 1)]
    return out

def sets():
    A = json.loads((D / "audit.json").read_text()); dev = {f.split("_")[0] for f in json.loads((D / "model-v2/train-data/labels.json").read_text())}; return A, dev

def dev():
    import river_check as RC
    L = json.loads(Path("work/indochine-100k/first-325/live-after-write-2026-12-07.json").read_text())["ann"]; P = RC.pictures(); A, dv = sets()
    nm = {r["sid"]: r["name"] for r in A}; half = lambda s: "W" if "(W)" in nm.get(s, "") else "E" if "(E)" in nm.get(s, "") else None
    R = {s: rough(P[s], L[s]["items"][0]["target"]["source"]["width"], half(s)) for s in L}
    e = [math.dist(R[r["sid"]][r["c"]], r["live"]) if r["c"] in R[r["sid"]] else 9e9 for r in A if r["sid"] in dv]
    print("training sheets", len(dv), "corners", len(e), "| none", sum(x > 1e9 for x in e), "median", round(np.median(e)), "within 100 px", sum(x <= 100 for x in e))
    for r, x in zip([r for r in A if r["sid"] in dv], e):
        if 100 < x: print("  ", r["name"], r["c"], "none" if x > 1e9 else round(x))
    OUT.write_text(json.dumps(R))

def net(which):
    sys.argv = [sys.argv[0], str(D / "model-v2/train-data")]
    import corner_model_325 as M, torch
    m = M.UNet(); m.load_state_dict(torch.load(D / "model-v2/model.pt", map_location="cpu")); m.eval()
    A, dv = sets(); R = json.loads(OUT.read_text()); OLD = {(r["sid"], r["c"]): r for r in json.loads((D / "model-v2/corners-all.json").read_text())}; rows = []
    for r in A:
        s, c = r["sid"], r["c"]
        if (s in dv) != (which == "dev"): continue
        o = json.loads((D / f"crops/{s}_{c}.json").read_text()); q = R[s].get(c); old = OLD[s, c]; row = dict(sid=s, name=r["name"], c=c, old=old["ok"], ok=False); rows.append(row)
        if q is None: row["why"] = "no border line"; continue
        row["rough"] = round(math.dist(q, (o[0] + 300, o[1] + 300)), 1)
        if max(abs(q[0] - o[0] - 300), abs(q[1] - o[1] - 300)) > 100: row["why"] = "outside the kept window"; continue
        fx, fy = c in ("NE", "SE"), c in ("SW", "SE"); a = np.asarray(Image.open(D / f"crops/{s}_{c}.png").convert("RGB"))
        a = np.ascontiguousarray(a[::-1 if fy else 1, ::-1 if fx else 1]); f = lambda x, y: (599 - x if fx else x, 599 - y if fy else y)
        x, y, sp, ht = M.predict(m, a, f(q[0] - o[0], q[1] - o[1])); x, y = f(x, y); row.update(ok=sp <= 3., new=[o[0] + x, o[1] + y], spread=round(sp, 2))
        if row["ok"] and old["ok"]: row["from_old"] = round(math.dist(row["new"], old["new"]), 2)
    was = [r for r in rows if r["old"]]; both = [r for r in was if r["ok"]]; far = [r for r in both if r["from_old"] > 12]; near = sum(r.get("rough", 9e9) <= 100 for r in rows)
    res = dict(set=which, corners=len(rows), answered_before=len(was), still=len(both), far=len(far), new_only=sum(r["ok"] and not r["old"] for r in rows), rough_near=near, median_from_old=float(np.median([r["from_old"] for r in both])),
               A=len(both) >= .85 * len(was), B=len(far) <= .02 * len(both), C=near >= .9 * len(rows), far_list=[(r["name"], r["c"], r["from_old"]) for r in far])
    print(json.dumps(res, indent=1, ensure_ascii=False)); (D / f"rough-score-{which}.json").write_text(json.dumps(dict(result=res, rows=rows), indent=1, ensure_ascii=False))

if __name__ == "__main__": dev() if sys.argv[1] == "dev" else net(sys.argv[2])
