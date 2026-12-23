"""The final positions (score/final-measure, with published_shift_m) of the 580 records as files for the site. Writes files only; the site is written by
scripts/georef_write.mjs, with Tuệ's yes. Starts from a fresh read of the live site (undo = what is live), and changes only the control points: masks stay.
  python3 scripts/placement/publish_final.py LIVE.json -> work/placement/publish-final/{new,undo}/<id>.json, report.json"""
import copy, json, math, shutil, sys
from pathlib import Path
P = Path(__file__).resolve().parents[2] / "work/placement"; OUT = P / "publish-final"; rd = lambda p: json.loads(Path(p).read_text())
LIVE = rd(sys.argv[1]); live = {i: a for e in ("1st", "2nd") for i, a in LIVE[e]["ann"].items()}; rows = {r["id"]: r for e in ("1st", "2nd") for r in LIVE[e]["rows"]}
S = rd(P / "vma_place/profiles/series.json")["published_shift_m"]; assert S == rd(P / "score/final-measure/measure.json")["summary"]["shift"]
FIXED = rd(P / "inputs/final-corrections.json")["corners"]; new = {f.stem: rd(f) for f in (P / "score/final-measure/printed").glob("*.json")}; assert len(new) == 580
for k in ("new", "undo"): shutil.rmtree(OUT / k, ignore_errors=True); (OUT / k).mkdir(parents=True)
(OUT / ".gitignore").write_text("*\n!.gitignore\n!report.json\n"); rep, absent = [], []
feats = lambda a: a["items"][0]["body"]["features"]
def fit(a):
    import numpy as np
    from scipy.interpolate import RBFInterpolator
    p = np.array([f["properties"]["resourceCoords"] for f in feats(a)], float); q = np.array([f["geometry"]["coordinates"][:2] for f in feats(a)], float); return RBFInterpolator(p, q, kernel="thin_plate_spline", degree=1)
for i, n in sorted(new.items()):
    if i not in live: absent.append((i, rows.get(i))); continue
    a = copy.deepcopy(live[i]); it = a["items"][0]
    it["body"] = {"type": "FeatureCollection", "transformation": {"type": "thinPlateSpline"}, "features": [{"type": "Feature", "properties": {"resourceCoords": f["properties"]["resourceCoords"]}, "geometry": {"type": "Point", "coordinates": [round(f["geometry"]["coordinates"][0] + S[0] / (111320 * math.cos(math.radians(f["geometry"]["coordinates"][1]))), 7), round(f["geometry"]["coordinates"][1] + S[1] / 110574, 7)]}} for f in feats(n)]}
    t, u = it["target"]["source"], n["items"][0]["target"]["source"]; assert len(feats(a)) == 9 and max(abs(t[k] - u[k]) for k in ("width", "height")) <= 2 and u.get("id", t["id"]) == t["id"], (i, t, u)
    px = [f["properties"]["resourceCoords"] for f in feats(a)]; d = fit(a)(px) - fit(live[i])(px); m = [math.hypot(x * 111320 * math.cos(math.radians(feats(a)[4]["geometry"]["coordinates"][1])), y * 110574) for x, y in d]
    (OUT / "new" / f"{i}.json").write_text(json.dumps(a)); (OUT / "undo" / f"{i}.json").write_text(json.dumps(live[i])); rep.append(dict(id=i, name=rows[i]["name"], status=rows[i]["status"], max_m=round(max(m), 1), min_m=round(min(m), 1)))
(OUT / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False)); v = sorted(r["max_m"] for r in rep)
print(len(rep), "files; largest move of a sheet: median", v[len(v) // 2], "| over 25 m:", [(r["name"], r["min_m"], r["max_m"]) for r in rep if r["max_m"] > 25]); print("not live:", absent); print("live but not in the 580:", [rows[i]["name"] for i in live if i not in new]); print("status", {s: sum(r["status"] == s for r in rep) for s in {r["status"] for r in rep}})
