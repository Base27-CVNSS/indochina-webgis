"""Publish package for run f: all 566 records (523 placed with no person, 43 with help). Writes files only; the site is written by scripts/georef_write.mjs.
Run after scripts/indochine100k/live_read_both.mjs:
  VMA_MAIN=... PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/publish_run_f.py
-> work/placement/publish-run-f/{auto,help,lines}/<id>.json, live-before.json (undo copy), report.json. Nine points a sheet, thin-plate spline, origin shift in;
the mask is the four corners, or the traced outline on 13 sheets (outlines.json). Public or draft is not touched."""
import contextlib, io, json, shutil, sys
from collections import Counter
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO / "docs/paper-placement/journal"))
with contextlib.redirect_stdout(io.StringIO()): import results_numbers as N
import numpy as np
OUT = REPO / "work/placement/publish-run-f"; LIVE = REPO / "work/indochine-100k/live-compare/live.json"; O = N.rd(REPO / "work/placement/inputs/outlines.json")
HOLD = {"Plaine des Jarres (E)|1st": "known error in run f: 225 read as 226, 1 km too far west; keeps its live position", "Pak-Hin-Boun (E)|1st": "NW corner about 114 m off by blind clicks (reference-check-2026-12-21.md); keeps its live position"}
L = N.rd(LIVE); warp, bonne = N.A.B.warp, N.A.RT.bonne
[shutil.rmtree(OUT / k, ignore_errors=True) for k in ("auto", "help", "lines")]; [(OUT / k).mkdir(parents=True) for k in ("auto", "help", "lines")]; shutil.copy(LIVE, OUT / "live-before.json"); (OUT / ".gitignore").write_text("*\n!.gitignore\n!report.json\n")
rep = []
for i in N.edge:
    e = N.ed[i]; row = next((r for r in L[e]["rows"] if r["id"] == i), None); r = dict(id=i, name=N.name[i], edition=e, edge=N.edge[i], how=N.how.get(i, "no person"), status=row and row["status"])
    if (h := HOLD.get(f"{N.name[i]}|{e}")): rep.append(dict(r, change="held", why=h)); continue
    if i not in L[e]["ann"]: rep.append(dict(r, change="no live annotation to start from")); continue
    live = L[e]["ann"][i]; ann = json.loads(json.dumps(live)); it = ann["items"][0]; W, H = it["target"]["source"]["width"], it["target"]["source"]["height"]; c = [N.corner[i][k] for k in ("NW", "NE", "SE", "SW")]; g = N.points[i]; assert len(g) == 9, r
    info = N.rd(REPO / f"work/indochine-100k/corner-finder/img/{i}.info.json"); assert (info["width"], info["height"]) == (W, H), (r, W, H, info["width"], info["height"])
    mask = [[min(max(x, 0), W), min(max(y, 0), H)] for x, y in (O[i]["outline_px"] if i in O else c)]
    it["target"]["selector"]["value"] = f'<svg width="{W}" height="{H}"><polygon points="' + " ".join(f"{round(x)},{round(y)}" for x, y in mask) + '" /></svg>'
    it["body"] = {"type": "FeatureCollection", "transformation": {"type": "thinPlateSpline"}, "features": [{"type": "Feature", "properties": {"resourceCoords": [round(float(v), 1) for v in x["pixel"]]}, "geometry": {"type": "Point", "coordinates": [round(float(v), 7) for v in x["lonlat"]]}} for x in g]}
    q = np.array([x["pixel"] for x in g], float); new = bonne(warp(ann)(q)); want = bonne(np.array([x["lonlat"] for x in g], float)); d = new - bonne(warp(live)(q)); m = np.hypot(*d.T)
    r |= dict(change="moves", outline=i in O, max_m=round(float(m.max()), 1), median_m=round(float(np.median(m)), 1), round_trip_m=round(float(np.hypot(*(new - want).T).max()), 2))
    (OUT / ("lines" if N.how.get(i) == "degree lines" else "help" if i in N.how else "auto") / f"{i}.json").write_text(json.dumps(ann)); rep.append(r)
(OUT / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False)); mv = [r for r in rep if r["change"] == "moves"]
print(len(rep), Counter((r["change"], r["edition"], r["status"]) for r in rep)); print("worst round trip", max(r["round_trip_m"] for r in mv), "| outlines", sum(r["outline"] for r in mv))
for lo, hi in ((0, 5), (5, 20), (20, 50), (50, 100), (100, 300), (300, 1e9)): print(f"  largest move {lo}-{hi} m:", sum(lo <= r["max_m"] < hi for r in mv))
for r in sorted(mv, key=lambda r: -r["max_m"])[:32]: print("  ", r["max_m"], r["median_m"], r["name"], r["edition"], r["how"], r["status"])
[print("  ", r) for r in rep if r["change"] != "moves" or r["status"] != "public"]
print("live rows outside the 566:", [(x["name"], e, x["status"]) for e in ("1st", "2nd") for x in L[e]["rows"] if x["id"] not in N.edge])
