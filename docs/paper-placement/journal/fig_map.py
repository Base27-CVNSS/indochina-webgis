"""Figure 8 of the article: the measured error of each of the 579 records on the map, by kind of edge, with the direction of the offset where it exceeds 600 m.
The error is the automatic measure (Section 4.2) where it reaches, and the check points elsewhere (hatched). Environment as in region.py; run ground_points.py first. Inputs: work/placement/score/final-measure/."""
import contextlib, io, sys; sys.argv = ["x", "none"]
with contextlib.redirect_stdout(io.StringIO()): import region as R
import numpy as np, geopandas as gpd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
from pathlib import Path
from vma_place.shape import projection
import json
from pyproj import Transformer
SC = R.H / "../../../work/placement/score/final-measure"; ST = json.loads((SC / "stats.json").read_text())
AM = json.loads((SC / "measure.json").read_text())["sheets"]
N, T, F = R.N, R.T, R.F; plt.rcParams.update({"font.family": "Arial", "font.size": 7.5}); k = 1000
ne = gpd.read_file(__import__("os").environ.get("NATURAL_EARTH") or Path.home() / "Work/Data/natural-earth/ne_50m_admin_0_countries.zip"); ne = ne[ne["ADMIN"].isin(["Vietnam", "Laos", "Cambodia", "Thailand", "China", "Myanmar", "Malaysia"])].clip((96, 6, 112, 26)).to_crs(projection(False))
COL = ((200, "#bee3f8", "up to 200 m"), (400, "#63b3ed", "200–400 m"), (600, "#f6ad55", "400–600 m"), (1e9, "#c53030", "over 600 m")); NONE = "#e2e8f0"
TR = Transformer.from_crs(4326, projection(False), always_xy=True)
def frame_of(i):
    if i in N.frame: return N.frame[i]
    c = np.array(CORNERS[i]); x, y = TR.transform(c[:, 0], c[:, 1]); return [min(x) / k, max(x) / k, min(y) / k, max(y) / k]
CORNERS = {}      # every sheet has a frame in results_numbers
SETTLED = json.loads((R.H / "sources.json").read_text())["not settled"]      # points of the sheet more than 600 m apart (sources.py)
def err(i):   # (error, east, north, by hand)
    if i in ST["auto"]: v = AM[i]["vector"]; return ST["auto"][i], v[0], v[1], False
    if i in T and T[i]["error_m"]: return F(T[i]["error_m"]), F(T[i]["east_m"]), F(T[i]["north_m"]), True
    return None
f, A = plt.subplots(1, 2, figsize=(6.6, 5.6)); drawn = 0
for a, e, t in zip(A, ("double", "single"), ("(a) Double and odd edges", "(b) Single edge")):
    ne.geometry.affine_transform([1 / k, 0, 0, 1 / k, 0, 0]).plot(ax=a, color="#fafaf8", edgecolor="#718096", lw=.6, zorder=0)
    I = [i for i in ST["edge"] if (ST["edge"][i] == "single") == (e == "single")]; I.sort(key=lambda i: -1 if not err(i) else -.5 if i in SETTLED else err(i)[0])      # two editions on one cell: the larger error on top
    top = {tuple(frame_of(i)): i for i in I}      # the sheet seen on each cell
    for i in I:
        fr = frame_of(i); x0, x1 = sorted(fr[:2]); y0, y1 = sorted(fr[2:]); E = err(i); drawn += 1
        a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=NONE if not E or i in SETTLED else next(c for lim, c, _ in COL if E[0] <= lim), ec="white", lw=.35, hatch="////" if E and E[3] else None, zorder=2 if E else 1))
        if E and E[0] > 600 and i not in SETTLED and np.hypot(E[1], E[2]) > E[0] / 2 and top[tuple(fr)] == i:      # no arrow where the readings point in different directions
            v = np.array([E[1], E[2]]); v = v / np.hypot(*v) * 17; c = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); a.annotate("", c + v, c - v, arrowprops=dict(arrowstyle="-|>", color="k", lw=.7, mutation_scale=5, shrinkA=0, shrinkB=0), zorder=5)
    a.set_xlim(-560, 560); a.set_ylim(-960, 740); a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([]); a.set_title(t, loc="left", fontsize=8.5); a.plot([-520, -320], [-900, -900], "k", lw=1.5); a.text(-420, -885, "200 km", ha="center", va="bottom", fontsize=7)
    for s, x, y in (("Cambodia", *((-235, -520) if e == "double" else (-60, -560))), ("Laos", -330, 40), ("Vietnam", 330, -760)): a.text(x, y, s, color="#4a5568", fontsize=7, style="italic", ha="center", zorder=6)
assert drawn == 579, drawn
f.legend(handles=[*(Patch(fc=c, label=t) for _, c, t in COL), Patch(fc="white", ec="#718096", hatch="////", label="measured by hand"), Patch(fc=NONE, ec="white", hatch="////", label="not settled"), Patch(fc=NONE, label="not measured")], loc="lower center", ncol=7, frameon=False, columnspacing=.9, handlelength=1.3); f.tight_layout(rect=(0, .04, 1, 1), w_pad=.6); f.savefig(R.H / "figures/fig-map-auto.png", dpi=300)
