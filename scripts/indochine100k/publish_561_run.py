"""Publish package for the 2nd edition from the reference run (its nine control points per sheet, thin-plate spline).
Writes files only. Run from the vma-indochine root after live_read_both.mjs:
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/publish_561_run.py
-> work/indochine-100k/publish-561-run/{ready/<id>.json, live-before.json, report.json}. Public sheets the run places only;
the mask is the frame through the four corner points. Drafts and sheets the run does not place are left alone."""
import json, shutil
import numpy as np
import blind_561 as B
from old_runner import route_325 as RT

W = B.ROOT if hasattr(B, "ROOT") else None
from pathlib import Path
W = Path("work/indochine-100k"); OUT = W / "publish-561-run"; READY = OUT / "ready"
RUN = Path("work/placement/runs/indochine-100k/2026-12-15-corpus-j2/indochine-100k-2nd/routing.json")
L = json.loads((W / "live-compare/live.json").read_text())["2nd"]; rows = {r["id"]: r for r in L["rows"]}
placed = {v["sheet"]: v for v in json.loads(RUN.read_text())["placed"].values()}
if READY.exists(): shutil.rmtree(READY)
READY.mkdir(parents=True); shutil.copy(W / "live-compare/live.json", OUT / "live-before.json")

def grid(c, n=3):
    nw, ne, se, sw = c; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    return np.array([nw * (1 - a) * (1 - b) + ne * a * (1 - b) + se * a * b + sw * (1 - a) * b for a, b in zip(u.ravel(), v.ravel())])

rep = []
for sid, row in rows.items():
    rec = dict(id=sid, name=row["name"], status=row["status"])
    if row["status"] != "public": rep.append(dict(rec, change="kept: not public")); continue
    if sid not in placed: rep.append(dict(rec, change="kept: the run does not place it")); continue
    g = placed[sid]["gcps"]; px = np.array([x["pixel"] for x in g], float); assert len(g) == 9, (row["name"], len(g))
    o = np.lexsort((px[:, 0], np.round(px[:, 1] / (np.ptp(px[:, 1]) / 4))))   # rows top to bottom, left to right
    px9 = px[o]; corners = [px9[0], px9[2], px9[8], px9[6]]
    live = L["ann"][sid]; ann = json.loads(json.dumps(live)); it = ann["items"][0]; src = it["target"]["source"]
    it["target"]["selector"]["value"] = f'<svg width="{src["width"]}" height="{src["height"]}"><polygon points="' + " ".join(f"{round(x)},{round(y)}" for x, y in corners) + '" /></svg>'
    it["body"] = {"type": "FeatureCollection", "transformation": {"type": "thinPlateSpline"}, "features": [
        {"type": "Feature", "properties": {"resourceCoords": x["pixel"]}, "geometry": {"type": "Point", "coordinates": x["lonlat"]}} for x in g]}
    same = it["body"] == live["items"][0]["body"] and it["target"]["selector"] == live["items"][0]["target"]["selector"]
    q = grid(corners); d = np.hypot(*(RT.bonne(B.warp(ann)(q)) - RT.bonne(B.warp(live)(q))).T)
    rec = dict(rec, change="identical" if same else "moves", how=placed[sid]["how"], max_m=round(float(d.max()), 1), median_m=round(float(np.median(d)), 1))
    if not same: (READY / f"{sid}.json").write_text(json.dumps(ann))
    rep.append(rec)
(OUT / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
from collections import Counter
print(Counter(r["change"] for r in rep)); mv = [r for r in rep if r["change"] == "moves"]
for lo, hi in ((0, 1), (1, 5), (5, 10), (10, 20), (20, 1e9)): print(f"  largest move {lo}-{hi} m:", sum(lo <= r["max_m"] < hi for r in mv))
for r in sorted(mv, key=lambda r: -r["max_m"])[:6]: print("   ", r["max_m"], r["name"], r["how"])
