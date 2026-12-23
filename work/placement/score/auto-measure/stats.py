"""Numbers for the Section 5 rewrite: the automatic measure (auto-measure.md) by edge and area, with check points where it does not reach."""
import csv, json, numpy as np
from pathlib import Path
import geopandas as gpd
J = Path("docs/paper-placement/journal"); S = Path("work/placement/score/auto-measure")
T = {r["sheet"]: r for r in csv.DictReader((J / "ground-566.tsv").open(), delimiter="\t")}
am = json.loads((S / "score.json").read_text())["base"]
for k, v in json.loads((S / "measure5.json").read_text()).items(): am[k] = v
ann = {f.stem: json.loads(f.read_text()) for f in Path("work/placement/publish-tied/new").glob("*.json")}
for f in (S / "annotations").glob("*.ann.json"): ann[f.name[:36]] = json.loads(f.read_text())
ctr = {i: np.array([f["geometry"]["coordinates"] for f in a["items"][0]["body"]["features"]]).mean(0) for i, a in ann.items()}
rows = list(csv.DictReader(open(S / "sheets-all-581-trial.tsv"), delimiter="\t"))
edge = {r["sheet"]: r.get("edge_checked") or r.get("edge") for r in rows}
for i in T: edge.setdefault(i, T[i]["edge"])
ne = gpd.read_file(Path.home() / "Work/Data/natural-earth/ne_50m_admin_0_countries.zip"); ne = ne[ne["ADMIN"].isin(["Vietnam", "Laos", "Cambodia", "Thailand", "China"])][["ADMIN", "geometry"]].to_crs(32648)
ids = sorted(ctr); g = gpd.GeoDataFrame({"sheet": ids}, geometry=gpd.points_from_xy(*np.array([ctr[i] for i in ids]).T), crs=4326).to_crs(32648)
land = dict(zip(*gpd.sjoin_nearest(g, ne).drop_duplicates("sheet")[["sheet", "ADMIN"]].values.T))
south = lambda i: land[i] == "Cambodia" or (land[i] == "Laos" and ctr[i][1] < 17)
print("positions", len(ctr), "edges", sum(i in edge for i in ctr))
auto = {i: am[i]["error_m"] for i in ctr if am.get(i, {}).get("measured")}
click = {i: float(T[i]["error_m"]) for i in T if T[i]["error_m"]}
print("auto", len(auto), "median", round(np.median(list(auto.values()))), ">600", sum(v > 600 for v in auto.values()))
rest = [i for i in ctr if i not in auto]; rc = [i for i in rest if i in click]
print("not auto", len(rest), "of them clicked", len(rc), ">600 by clicks", sum(click[i] > 600 for i in rc), "median", round(np.median([click[i] for i in rc])))
comb = {**{i: click[i] for i in rc}, **auto}
print("combined", len(comb), "median", round(np.median(list(comb.values()))), ">600", sum(v > 600 for v in comb.values()))
for grp, f in (("south single", lambda i: south(i) and edge.get(i) == "single"), ("south double", lambda i: south(i) and edge.get(i) == "double"), ("else single", lambda i: not south(i) and edge.get(i) == "single"), ("else double", lambda i: not south(i) and edge.get(i) == "double"), ("odd", lambda i: edge.get(i) not in ("single", "double"))):
    I = [i for i in ctr if f(i)]; a = [auto[i] for i in I if i in auto]; c = [i for i in I if i not in auto and i in click]
    print(f"{grp:13s} records {len(I):3d} auto {len(a):3d} med {round(np.median(a)) if a else '-'} >600 {sum(v>600 for v in a):2d} | clicks on rest {len(c):3d} >600 {sum(click[i]>600 for i in c)} | not measured {len(I)-len(a)-len(c)}")
for e in ("1st", "2nd"):
    pass
json.dump({"auto": auto, "south": {i: bool(south(i)) for i in ctr}, "edge": {i: edge.get(i) for i in ctr}}, open(S / "stats.json", "w"))
