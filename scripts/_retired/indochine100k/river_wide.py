"""Each window of the river check against the blind click inside it, searching 2 km and 6 km (rule: docs/research/river-wide.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/river_wide.py
Run from the vma-indochine root. Local data only; nothing is moved."""
import json
from multiprocessing import get_context
import numpy as np
from matplotlib.path import Path as MP
import river_check as RC, river_sweep as RS

M, B, RT = RC.M, RC.B, RC.RT
FOLDERS = ("blind-561", "blind-print", "blind-mixed", "blind-flags", "blind-neighbours", "blind-windows")
G = {}

def one(sid):
    L, lines, box, pics, pts, names = G["data"]; ann = L["2nd"]["ann"][sid]
    blue, inside, origin = RC.on_ground(ann, pics[sid]); (x0, y1), (ny, nx) = origin, blue.shape
    rows = []
    for p in pts[sid]:
        ours = RT.bonne(B.warp(ann)(np.array([p["pixel"]], float)))[0]; now = RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]
        j = min(2, max(0, int((ours[0] - x0) / RC.CELL * 3 / nx))); i = min(2, max(0, int((y1 - ours[1]) / RC.CELL * 3 / ny)))
        rows.append(dict(sheet=sid, name=names[sid], window=3 * i + j, click=[round(float(v)) for v in ours - now]))
    for km, r in ((2, 67), (6, 200)):
        RC.R = r
        ws = RC.windows(blue, inside, RC.draw_lines(lines, box, origin, blue.shape), RS.ST)
        for row in rows: row[f"river_{km}km"] = None if ws[row["window"]] is None else [float(v) for v in ws[row["window"]]]
    return rows

def main():
    out = RC.W / "wide.json"; assert not out.exists(), "scored once"
    L, lines, box, pics = RS.load(); names = {r["id"]: r["name"] for r in L["2nd"]["rows"] if r["status"] == "public"}
    pts = {}
    for f in FOLDERS:
        for sid, v in json.loads((M.ROOT / f / "points.json").read_text())["sheets"].items():
            if sid in names and sid in pics and v["pairs"]: pts.setdefault(sid, []).extend(v["pairs"])
    G["data"] = L, lines, box, pics, pts, names; rows = []
    with get_context("fork").Pool(4) as pool:
        for r in pool.imap_unordered(one, sorted(pts)): rows += r
    size = lambda v: float(np.hypot(*v)); res = dict(sheets=len(pts), clicks=len(rows))
    for km in (2, 6):
        k = f"river_{km}km"; bad = [r for r in rows if size(r["click"]) > 600]; good = [r for r in rows if size(r["click"]) <= 300]
        ba, ga = [r for r in bad if r[k]], [r for r in good if r[k]]
        agree = lambda x: sum(size(np.subtract(r[k], r["click"])) <= 300 for r in x)
        res[k] = dict(bad=len(bad), bad_answered=len(ba), bad_agree=agree(ba), good=len(good), good_answered=len(ga), good_agree=agree(ga), good_said_over_600=sum(size(r[k]) > 600 for r in ga))
    s = res["river_6km"]
    res["marks"] = dict(A=s["bad_answered"] > 0 and s["bad_agree"] >= .6 * s["bad_answered"], B=s["good_answered"] > 0 and s["good_said_over_600"] <= .1 * s["good_answered"], C=s["bad_answered"] >= .5 * s["bad"])
    res["verdict"] = "pass" if all(res["marks"].values()) else "fail"
    out.write_text(json.dumps(dict(result=res, rows=rows), indent=1, ensure_ascii=False)); print(json.dumps(res, indent=1))
    for r in rows:
        if r["name"] in ("Srépok (E)", "An Diêm (W)", "Luân Châu (E)", "Diên Biên Phu (W)", "Muong Khoua (W)", "Attopeu (E)", "Cheom Ksan (E)"):
            print(r["name"], "window", r["window"], "click", r["click"], "2km", r["river_2km"], "6km", r["river_6km"])

if __name__ == "__main__": main()
