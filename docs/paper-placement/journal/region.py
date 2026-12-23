"""Where the large errors lie, and which way: ground error by present-day country, direction of the offsets, and the relief match (no operator) beside the blind points.
Development. Reads ground-points.tsv, results-sheets.tsv and the relief matches; writes region.json. Environment as in ground_points.py.
The country is that of the sheet's center (Natural Earth, the nearest one for a center at sea), so the groups are not drawn around the errors."""
import contextlib, csv, io, json, math, sys; sys.argv = ["x", "none"]
from collections import Counter
from pathlib import Path
import geopandas as gpd, numpy as np
from scipy.stats import fisher_exact
with contextlib.redirect_stdout(io.StringIO()): import results_numbers as N
H = Path(__file__).parent; T = {r["sheet"]: r for r in csv.DictReader((H / "ground-points.tsv").open(), delimiter="\t")}; F = float
at = {i: np.array([p["lonlat"] for p in N.points[i]], float).mean(0) for i in T}
ne = gpd.read_file(__import__("os").environ.get("NATURAL_EARTH") or Path.home() / "Work/Data/natural-earth/ne_50m_admin_0_countries.zip"); ne = ne[ne["ADMIN"].isin(["Vietnam", "Laos", "Cambodia", "Thailand", "China"])][["ADMIN", "geometry"]].to_crs(32648)
g = gpd.GeoDataFrame({"sheet": list(at)}, geometry=gpd.points_from_xy(*np.array(list(at.values())).T), crs=4326).to_crs(32648); j = gpd.sjoin_nearest(g, ne).drop_duplicates("sheet")
land = dict(zip(j["sheet"], j["ADMIN"])); M = [i for i in T if T[i]["error_m"]]; far = {i for i in M if F(T[i]["error_m"]) > 600}
rnd = {r["sheet"] for r in csv.DictReader((H / "results-sheets.tsv").open(), delimiter="\t") if r["random"] == "1"}
part = lambda i: {"Vietnam": "Vietnam", "Cambodia": "Cambodia", "Laos": "southern Laos" if at[i][1] < 17 else "northern Laos"}.get(land[i], "China and Thailand")
O = {"by country": {}}
for p in ("Cambodia", "southern Laos", "northern Laos", "Vietnam", "China and Thailand"):
    I = [i for i in T if part(i) == p]; m = [i for i in I if i in M]; r = [i for i in m if i in rnd]
    O["by country"][p] = dict(records=len(I), measured=len(m), far=len(far & set(m)), median=round(float(np.median([F(T[i]["error_m"]) for i in m]))), cleared=sum(T[i]["machine"] == "cleared" for i in I), random=len(r), random_far=len(far & set(r)),
        by_edge={f"{e} {k}": [len(far & {i for i in m if T[i]["edition"] == e and T[i]["edge"] == k}), sum(T[i]["edition"] == e and T[i]["edge"] == k for i in m)] for e, k in (("2nd", "single"), ("2nd", "double"), ("1st", "double"))})
S = lambda i: part(i) in ("Cambodia", "southern Laos"); two = lambda I: [len(far & {i for i in I if S(i)}), sum(S(i) for i in I), len(far & {i for i in I if not S(i)}), sum(not S(i) for i in I)]
for k, I in (("south against the rest, measured", M), ("south against the rest, random", [i for i in M if i in rnd]), ("south against the rest, 2nd edition single", [i for i in M if T[i]["edition"] == "2nd" and T[i]["edge"] == "single"]), ("south against the rest, 2nd edition double", [i for i in M if T[i]["edition"] == "2nd" and T[i]["edge"] == "double"])):
    a, b, c, d = two(I); O[k] = [f"{a} of {b}", f"{c} of {d}", float(fisher_exact([[a, b - a], [c, d - c]])[1])]
def way(I):
    v = np.array([[F(T[i]["east_m"]), F(T[i]["north_m"])] for i in I]); u = v / np.hypot(*v.T)[:, None]; return dict(n=len(I), west=int((v[:, 0] < 0).sum()), south=int((v[:, 1] < 0).sum()), median=np.median(v, 0).round().tolist(), rayleigh_p=float(f"{np.exp(-len(u) * np.hypot(*u.mean(0)) ** 2):.6g}"))
O["direction"] = {"up to 600 m": way([i for i in M if i not in far]), "over 600 m": way(far), "over 600 m, Cambodia and southern Laos": way([i for i in far if S(i)]), "over 600 m, elsewhere": way([i for i in far if not S(i)])}
# relief, matched on the printed origin with no operator: what is left of its offset after the shift, as placed minus ground
R = {}
for k in (0, 1):
    for r in json.loads((N.REPO / f"work/indochine-100k/terrain-grid-561.part{k}.json").read_text()):
        if r["accepted"]: R[next(r[c] for c in ("sheet", "id", "map_id", "uuid") if c in r)] = np.array([N.MOVE[0] - r["east_m"], N.MOVE[1] - r["north_m"]])
both = [i for i in R if i in M]; O["relief"] = dict(matched=len(R), measured_too=len(both), relief_over_600=sorted(((N.name[i], part(i), R[i].round().tolist(), T[i]["error_m"], [T[i]["east_m"], T[i]["north_m"]]) for i in R if np.hypot(*R[i]) > 600), key=str),
    far=sorted((N.name[i], part(i), R[i].round().tolist(), int(np.hypot(*R[i])), T[i]["error_m"], [T[i]["east_m"], T[i]["north_m"]]) for i in both if i in far), table=dict(Counter(f"relief {'over' if np.hypot(*R[i]) > 600 else 'up to'} 600, points {'over' if i in far else 'up to'} 600" for i in both)))
# region and edge together: records, measured, over 600 m, never examined; and in the random sample
def cell(I): return dict(records=len(I), measured=sum(i in M for i in I), far=len(far & set(I)), not_examined=sum(T[i]["state"] == "never shown" for i in I), not_measurable=sum(T[i]["state"] == "tried" for i in I), median=round(float(np.median([F(T[i]["error_m"]) for i in I if i in M]))), random=sum(i in rnd and i in M for i in I), random_far=len(far & rnd & set(I)))
O["region and edge"] = {f"{r}, {e}": cell([i for i in T if S(i) == s and T[i]["edge"] == e]) for r, s in (("Cambodia and southern Laos", True), ("elsewhere", False)) for e in ("single", "double")}
# the far sheets, by how sure they are: every point over 600 m
(H / "region.json").write_text(json.dumps(O, indent=1, ensure_ascii=False)); print(json.dumps(O, ensure_ascii=False, indent=0))
