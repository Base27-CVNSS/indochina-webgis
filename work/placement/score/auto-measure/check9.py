"""RECORD ONLY (22 Dec 2026): run in the session scratchpad; its paths are that session's and are not rebuilt here. Its output is kept in this folder (measure5.json, annotations/, readings-5/). final_rerun.sh does not run it; to measure these records again, port it to automeasure.py.
The automatic check (rivers and hills, rule of error-map-2.md, unchanged) on the 9 records of the 580 trial that were placed automatically.
Readings as river_bend.offsets() made them on 15 Dec, on the trial's positions; supported against the readings of all sheets; verdict as blind_cleared.triage().
Run from the vma-indochine root: PYTHONPATH=work/placement:scripts/indochine100k:scripts/_retired/indochine100k python3 check9.py pics|read|judge"""
import json, sys, copy
from pathlib import Path
import numpy as np
S = Path("/private/tmp/claude-501/s/588801336522/scratchpad/run"); OUT = S / "check9"; T = S / "wt/work/placement/runs/all-581-trial"
NINE = [l.split("\t")[0] for l in (T / "sheets.tsv").read_text().splitlines()[1:] if l.split("\t")[0] in set((S / "ids14.txt").read_text().strip().split(",")) and l.split("\t")[4] == "placed"]
def placed(i):
    for b in ("second-look", "results"):
        f = T / b / "2nd" / "verdict" / f"{i}.json"
        if f.exists() and not json.loads(f.read_text())["declined"]: return json.loads(f.read_text())["answer"]
def size(i): return json.loads((S / "wt/work/indochine-100k/corner-finder/img" / f"{i}.info.json").read_text())
def ann(i):
    a = placed(i); w, h = size(i)["width"], size(i)["height"]; g = a["gcps"]; c = [x["pixel"] for x in g]
    from vma_place.shape import CORNERS
    cf = next(f for f in (T / "second-look/2nd/corners" / f"{i}.json", T / "results/2nd/corners" / f"{i}.json") if f.exists())
    q = [json.loads(cf.read_text())["answer"][k]["px"] for k in CORNERS]
    return {"items": [{"target": {"source": {"width": w, "height": h}, "selector": {"value": '<svg><polygon points="%s" /></svg>' % " ".join(f"{x:.0f},{y:.0f}" for x, y in q)}},
            "body": {"transformation": {"type": "thinPlateSpline"}, "features": [{"properties": {"resourceCoords": x["pixel"]}, "geometry": {"coordinates": x["lonlat"]}} for x in g]}}]}
def pics():
    from vma_place import cut
    cut.tools(); cut.left = 1500
    for i in NINE:
        f = OUT / f"{i}.jpg"
        if f.exists(): continue
        w, h = cut.scan_size(i); cut.V.fetch_crop_level0(cut.BASE + i, 0, 0, w, h, 1272, max_workers=4).convert("RGB").save(f, quality=90); print(i[:8], w, h, "left", cut.left, flush=True)
def read():
    import river_bend as RB, river_sweep as RS
    L, lines, box, pics_ = RS.load()
    for i in NINE: L["2nd"]["ann"][i] = ann(i); pics_[i] = str(OUT / f"{i}.jpg")
    RB.G["data"] = (L, lines, box, pics_); got = {}
    for i in NINE: got[i] = RB.one(i)[1]; print(i[:8], len(got[i]), "squares", sum(bool(q["rivers"]) for q in got[i]), "rivers", sum(bool(q["hills"]) for q in got[i]), "hills", flush=True)
    (OUT / "offsets-9.json").write_text(json.dumps(got))
def judge():
    from scipy.spatial import cKDTree
    old = json.loads(Path("work/indochine-100k/river-check/bend/offsets.json").read_text()); new = json.loads((OUT / "offsets-9.json").read_text()); got = {**old, **new}
    at, v, own = [], [], []
    for s, o in got.items():
        for q in o:
            for w in ("rivers", "hills"):
                if q[w]: at.append(q["at"]); v.append(q[w]); own.append(s)
    at, v, own = np.array(at), np.array(v), np.array(own); d = np.hypot(*v.T)
    sup = np.array([(np.hypot(*(v[n] - v[i]).T) <= 500).sum() - 1 >= 2 for i, n in enumerate(cKDTree(at).query_ball_point(at, 9000))])
    names = json.loads(Path("work/placement/inputs/sheet-names.json").read_text())["names"]; res = {}
    for s in new:
        m = own == s; k = m & sup; M = float(np.median(d[k])) if k.sum() >= 3 else None
        res[s] = dict(name=names[s], readings=int(m.sum()), supported=int(k.sum()), median_m=None if M is None else round(M),
                      verdict="inconclusive" if M is None else "cleared" if M <= 300 and k.sum() >= .5 * m.sum() else "flagged" if M > 600 else "inconclusive")
        print(names[s], res[s])
    (OUT / "verdicts-9.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
{"pics": pics, "read": read, "judge": judge}[sys.argv[1]]()
