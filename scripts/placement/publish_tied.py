"""The tied positions (vma_place/final.py) of all 566 records as files for the site. Writes files only; the site is written by scripts/georef_write.mjs, with Tuệ's yes.
Starts from the files loaded on 21 December (publish-run-f, publish-two), which are also the undo copy. Read the live site again and compare before loading.
  VMA_MAIN=... PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/publish_tied.py -> work/placement/publish-tied/{new,undo}/<id>.json, report.json"""
import contextlib, io, json, shutil, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO / "docs/paper-placement/journal"))
with contextlib.redirect_stdout(io.StringIO()): import results_numbers as N
import numpy as np
P = REPO / "work/placement"; OUT = P / "publish-tied"; warp, bonne = N.A.B.warp, N.A.RT.bonne; FIXED = N.rd(P / "inputs/final-corrections.json")["corners"]; O = N.rd(P / "inputs/outlines.json"); rep = []
for k in ("new", "undo"): shutil.rmtree(OUT / k, ignore_errors=True); (OUT / k).mkdir(parents=True)
(OUT / ".gitignore").write_text("*\n!.gitignore\n!report.json\n")
for i in N.edge:
    src = [p for p in (P / "publish-two" / f"{i}.json", *(P / "publish-run-f" / k / f"{i}.json" for k in ("auto", "help", "lines"))) if p.exists()]; assert src, (i, N.name[i])
    was = json.loads(src[0].read_text()); ann = json.loads(json.dumps(was)); it = ann["items"][0]; W, H = it["target"]["source"]["width"], it["target"]["source"]["height"]; g = N.points[i]; assert len(g) == 9
    if i in FIXED:      # the mask follows a corrected corner; every other mask stays
        assert i not in O; it["target"]["selector"]["value"] = f'<svg width="{W}" height="{H}"><polygon points="' + " ".join(f"{round(x)},{round(y)}" for x, y in (N.corner[i][c] for c in ("NW", "NE", "SE", "SW"))) + '" /></svg>'
    it["body"] = {"type": "FeatureCollection", "transformation": {"type": "thinPlateSpline"}, "features": [{"type": "Feature", "properties": {"resourceCoords": list(x["pixel"])}, "geometry": {"type": "Point", "coordinates": list(x["lonlat"])}} for x in g]}
    q = np.array([x["pixel"] for x in g], float); new = bonne(warp(ann)(q)); d = np.hypot(*(new - bonne(warp(was)(q))).T); trip = np.hypot(*(new - bonne(np.array([x["lonlat"] for x in g], float))).T).max()
    (OUT / "new" / f"{i}.json").write_text(json.dumps(ann)); (OUT / "undo" / f"{i}.json").write_text(json.dumps(was)); rep.append(dict(id=i, name=N.name[i], edition=N.ed[i], edge=N.edge[i], max_m=round(float(d.max()), 1), round_trip_m=round(float(trip), 2), mask_changed=i in FIXED))
(OUT / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False)); m = np.array([r["max_m"] for r in rep])
print(len(rep), "files | largest move: median", np.median(m), "over 50 m", int((m > 50).sum()), "max", m.max(), "| worst round trip", max(r["round_trip_m"] for r in rep), "| masks changed", sum(r["mask_changed"] for r in rep))
