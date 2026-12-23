"""Publish package for the 1st edition: the run the paper reports (2026-12-14-corpus-f), its corners and frames plus the
pipeline's own shift. Writes files only; nothing goes to the site.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/publish_325.py
Run from the vma-indochine root, after live_read_both.mjs. Writes work/indochine-100k/publish-325/{ready/<id>.json,
live-before.json (undo copy), report.json}. Each annotation: 5 x 5 points over the frame, thin-plate spline; the mask is
the run's frame. Sheets the run does not place are left out (they keep their live position)."""
import json, shutil
import numpy as np
import blind_mixed as M, blind_561 as B
from old_runner import route_325 as RT

OUT = M.ROOT / "publish-325"; READY = OUT / "ready"
L = json.loads((M.ROOT / "live-compare/live.json").read_text())["1st"]; rows = {r["id"]: r for r in L["rows"]}
S = RT.sheets(); placed = M.placed("1st"); shift = np.array(RT.P["shift_m"]); print("shift", shift, "live read", L.get("read_at"))
if READY.exists(): shutil.rmtree(READY)
READY.mkdir(parents=True); shutil.copy(M.ROOT / "live-compare/live.json", OUT / "live-before.json")

def grid(c, n):
    nw, ne, se, sw = c; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    return np.array([nw * (1 - a) * (1 - b) + ne * a * (1 - b) + se * a * b + sw * (1 - a) * b for a, b in zip(u.ravel(), v.ravel())])

rep = []
for sid, row in rows.items():
    rec = dict(id=sid, name=row["name"], status=row["status"])
    if sid not in placed: rep.append(dict(rec, change="kept: the run does not place it")); continue
    s = S[sid]; f, ok = RT.place(s); r = s["rect"]
    base = f(np.array([[0, 0], [1000, 0], [0, 1000]], float)); A = np.c_[base[1] - base[0], base[2] - base[0]] / 1000
    corners = [np.linalg.solve(A, np.array(r[k], float) - base[0]) + 0 for k in ("NW", "NE", "SE", "SW")]
    live = L["ann"][sid]; src = live["items"][0]["target"]["source"]; W_, H_ = src["width"], src["height"]
    cs = np.array(corners); assert (cs > -0.05 * W_).all() and (cs[:, 0] < 1.05 * W_).all() and (cs[:, 1] < 1.05 * H_).all(), (row["name"], cs)
    px = grid(corners, 5); m = f(px) + shift
    ll = np.c_[RT.INV.transform(m[:, 0], m[:, 1])]
    ann = json.loads(json.dumps(live)); it = ann["items"][0]
    poly = " ".join(f"{round(x)},{round(y)}" for x, y in cs)
    it["target"]["selector"]["value"] = f'<svg width="{W_}" height="{H_}"><polygon points="{poly}" /></svg>'
    it["body"] = {"type": "FeatureCollection", "transformation": {"type": "thinPlateSpline"}, "features": [
        {"type": "Feature", "properties": {"resourceCoords": [round(float(a), 1) for a in p]}, "geometry": {"type": "Point", "coordinates": [round(float(a), 7) for a in q]}}
        for p, q in zip(px, ll)]}
    (READY / f"{sid}.json").write_text(json.dumps(ann))
    q = grid(corners, 3); new = RT.bonne(B.warp(ann)(q)); old = RT.bonne(B.warp(live)(q)); want = f(q) + shift
    d = np.hypot(*(new - old).T); d0 = old - new
    rep.append(dict(rec, change="moves", how=placed[sid][1]["how"], max_m=round(float(d.max())), median_m=round(float(np.median(d))),
                    east_m=round(float(np.median(d0[:, 0]) * -1)), north_m=round(float(np.median(d0[:, 1]) * -1)),
                    round_trip_m=round(float(np.hypot(*(new - want).T).max()), 2)))
(OUT / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
mv = [x for x in rep if x["change"] == "moves"]
print("live 1st-edition sheets", len(rep), "| in package", len(mv), "| kept", len(rep) - len(mv), "| worst round trip m", max(x["round_trip_m"] for x in mv))
for lo, hi in ((0, 20), (20, 50), (50, 100), (100, 200), (200, 400), (400, 1e9)):
    print(f"  moves {lo}-{hi} m (largest corner move):", sum(lo <= x["max_m"] < hi for x in mv))
print("  median move east", np.median([x["east_m"] for x in mv]), "north", np.median([x["north_m"] for x in mv]))
