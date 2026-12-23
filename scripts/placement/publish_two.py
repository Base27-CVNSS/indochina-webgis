"""The two sheets held back on 21 Dec, now from run g: writes files only (scripts/georef_write.mjs writes the site).
  VMA_MAIN=... PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/publish_two.py -> work/placement/publish-two/<id>.json"""
import contextlib, io, json, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO / "docs/paper-placement/journal"))
with contextlib.redirect_stdout(io.StringIO()): import results_numbers as N
import numpy as np
OUT = REPO / "work/placement/publish-two"; OUT.mkdir(exist_ok=True); (OUT / ".gitignore").write_text("*\n!.gitignore\n"); L = N.rd(REPO / "work/indochine-100k/live-compare/live.json")["1st"]; warp, bonne = N.A.B.warp, N.A.RT.bonne
for i in ("4860f2ef-c283-4aca-9b9c-c2aba578eacd", "d60287ef-6904-49ab-8ec6-e24a648d25cb"):
    live = L["ann"][i]; ann = json.loads(json.dumps(live)); it = ann["items"][0]; W, H = it["target"]["source"]["width"], it["target"]["source"]["height"]; g = N.points[i]; assert len(g) == 9
    it["target"]["selector"]["value"] = f'<svg width="{W}" height="{H}"><polygon points="' + " ".join(f"{round(x)},{round(y)}" for x, y in (N.corner[i][k] for k in ("NW", "NE", "SE", "SW"))) + '" /></svg>'
    it["body"] = {"type": "FeatureCollection", "transformation": {"type": "thinPlateSpline"}, "features": [{"type": "Feature", "properties": {"resourceCoords": [round(float(v), 1) for v in x["pixel"]]}, "geometry": {"type": "Point", "coordinates": [round(float(v), 7) for v in x["lonlat"]]}} for x in g]}
    q = np.array([x["pixel"] for x in g], float); want = bonne(np.array([x["lonlat"] for x in g], float)); m = np.hypot(*(bonne(warp(ann)(q)) - bonne(warp(live)(q))).T); f0 = np.array([x["geometry"]["coordinates"] for x in it["body"]["features"]])
    (OUT / f"{i}.json").write_text(json.dumps(ann)); (OUT / f"{i}.live-before.json").write_text(json.dumps(live)); print(N.name[i], N.frame[i], "moves at most", round(float(m.max())), "m, median", round(float(np.median(m))), "| round trip", round(float(np.hypot(*(bonne(warp(ann)(q)) - want).T).max()), 2))
