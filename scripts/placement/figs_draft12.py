"""Figures 1, 3 and 4 of draft 12. Local data only.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/figs_draft12.py"""
import json
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import accuracy_all as A
OUT = "docs/paper-placement/figures/"; plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans"})

# Figure 1: the three errors, each a real case
from matplotlib.image import imread
from matplotlib.patches import Polygon
MAG = (214 / 255, 0, 140 / 255)
fig = plt.figure(figsize=(7.2, 8.6)); g = fig.add_gridspec(3, 1, height_ratios=[1.0, 0.95, 0.95], hspace=.62)
# 1 wrong cell: Kralanh (W), first edition: the printed corner value against the catalog's cell
g1 = g[0].subgridspec(1, 2, width_ratios=[1, 1.15], wspace=.08)
a = fig.add_subplot(g1[0]); im = imread("docs/paper-placement/figures/fig1-panel1.jpg")
a.imshow(im); a.set_xticks([]); a.set_yticks([])
a.add_patch(plt.Rectangle((110, 64), 92, 36, fill=False, ec=MAG, lw=1.6))
a.set_title("1  Wrong cell: Kralanh (W), 1st edition", loc="left", fontsize=9, fontweight="bold")
a.set_xlabel("south-west corner as printed; boxed: 300 K,\nthat is 300 km west of the central meridian", fontsize=7)
a = fig.add_subplot(g1[1]); sid = "3f82b037-dfbf-41d4-bb81-2b87874238bc"
def outline(ann):
    f = ann["items"][0]["body"]["features"]; px = np.array([x["properties"]["resourceCoords"] for x in f], float)
    c = np.array([x["geometry"]["coordinates"] for x in f]); s_, d_ = px.sum(1), px[:, 0] - px[:, 1]
    k = [s_.argmin(), d_.argmax(), s_.argmax(), d_.argmin()]; return A.RT.bonne(c[k]) / 1000
true = outline(A.L["1st"]["ann"][sid]); ctr = true.mean(0)
for s2, ann in A.L["1st"]["ann"].items():
    if ("1st", s2) not in A.pub or s2 == sid: continue
    q = outline(ann)
    if np.abs(q.mean(0) - ctr).max() < 130: a.add_patch(Polygon(q, closed=True, fill=False, ec="0.8", lw=.5))
cat = true + [75, 0]
a.add_patch(Polygon(cat, closed=True, fc="0.92", ec="0.3", ls="--", lw=1.2))
a.add_patch(Polygon(true, closed=True, fc=MAG + (0.25,), ec=MAG, lw=1.5))
a.annotate("", xy=true.mean(0), xytext=cat.mean(0), arrowprops=dict(arrowstyle="->", lw=1.2, shrinkA=0, shrinkB=0))
a.text(*cat.mean(0) + [0, 29], "where the catalog\nfiled it (225 K)", ha="center", va="bottom", fontsize=7)
a.text(*true.mean(0) + [0, 29], "where the print\nputs it (300 K)", ha="center", va="bottom", fontsize=7, color=MAG)
a.set_xlim(ctr[0] - 45, ctr[0] + 115); a.set_ylim(ctr[1] - 40, ctr[1] + 62); a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])
a.set_xlabel("75 km apart; a fit to the frame is perfect in either cell", fontsize=7)
# 2 wrong origin, 3 displaced content: today's water (magenta) over the scan, before and after a move
def pair(gs, path, title, left, right, under, bar_m, half_m):
    a = fig.add_subplot(gs); im = imread(path); a.imshow(im); a.axis("off"); w, h = im.shape[1], im.shape[0]
    a.set_title(title, loc="left", fontsize=9, fontweight="bold", pad=28)
    a.text(w * .25, -8, left, ha="center", va="bottom", fontsize=7.5); a.text(w * .75, -8, right, ha="center", va="bottom", fontsize=7.5)
    px = bar_m / (2 * half_m) * (w - 24) / 2
    a.plot([12, 12 + px], [h - 14, h - 14], color="k", lw=3, solid_capstyle="butt"); a.text(12, h - 24, f"{bar_m} m", fontsize=7, va="bottom")
    a.text(w / 2, h + 10, under, ha="center", va="top", fontsize=7.5)
pair(g[1], "docs/paper-placement/figures/fig1-panel2.jpg", "2  Wrong origin: Hai Phong (E), 2nd edition",
     "as published:\ntoday's coast misses the drawn one", "moved 514 m east:\nthey meet",
     "Every sheet is off by the same 514 m, so sheets still join each other; found by relief and ground points.", 514, 1500)
pair(g[2], "docs/paper-placement/figures/fig1-panel3.jpg", "3  Displaced content: Attopeu (E), 2nd edition",
     "as placed (frame correct):\ntoday's river misses the drawn one", "drawing moved about 1 km:\nthey meet",
     "Here the drawing inside a correct frame is off; found by blind ground points and today's rivers.", 1000, 2500)
fig.text(.5, .055, "Magenta line: today's water (OpenStreetMap). Gray in panel 1: neighboring sheets.", ha="center", fontsize=7.5, color=MAG)
fig.savefig(OUT + "fig1-three-errors.png", dpi=300, bbox_inches="tight")

# Figure 3: blind random 2nd-edition sheets, error before and after the correction
P = A.points(("blind-561",)); C = np.array([514, -27])
fig, a = plt.subplots(figsize=(5.2, 6.2))
allc = []
for sid, ann in A.L["2nd"]["ann"].items():
    if ("2nd", sid) not in A.pub: continue
    f = ann["items"][0]["body"]["features"]; allc.append(np.mean([x["geometry"]["coordinates"] for x in f], 0))
allc = np.array(allc)
import geopandas as gpd
ne = gpd.read_file("~/Work/Data/natural-earth/ne_50m_admin_0_countries.zip")
ne = ne[ne["ADMIN"].isin(["Vietnam", "Laos", "Cambodia", "Thailand", "China"])]
ne.boundary.plot(ax=a, color="0.6", lw=.5)
a.scatter(allc[:, 0], allc[:, 1], s=4, c="0.85", lw=0)
a.plot(105.8397, 21.0325, marker="*", ms=8, c="k"); a.text(105.95, 21.12, "Hanoi (origin)", fontsize=7)
K = 100 / 111000
for (ed, sid), ps in P.items():
    if ed != "2nd" or len(ps) < 2: continue
    e = np.median([np.array(x) for k, x in ps], 0); f = A.L["2nd"]["ann"][sid]["items"][0]["body"]["features"]
    c = np.mean([x["geometry"]["coordinates"] for x in f], 0)
    for v, col in ((-(e - C), "0.55"), (-e, "k")):
        a.annotate("", xy=(c[0] + v[0] * K / np.cos(np.radians(c[1])), c[1] + v[1] * K), xytext=c,
                   arrowprops=dict(arrowstyle="->", color=col, lw=1, shrinkA=0, shrinkB=0))
a.plot([], [], color="0.55", label="before the correction"); a.plot([], [], color="k", label="after")
x0, y0 = allc[:, 0].min() + .3, allc[:, 1].min() + .3
a.annotate("", xy=(x0 + 500 * K / np.cos(np.radians(y0)), y0), xytext=(x0, y0), arrowprops=dict(arrowstyle="-", lw=1.5, shrinkA=0, shrinkB=0)); a.text(x0, y0 + .25, "500 m (×100)")
a.set_xlim(allc[:, 0].min() - .5, allc[:, 0].max() + .5); a.set_ylim(allc[:, 1].min() - .5, allc[:, 1].max() + .5); a.set_aspect(1 / np.cos(np.radians(15))); a.set_xlabel("longitude"); a.set_ylabel("latitude"); a.legend(frameon=False, loc="center left")
fig.savefig(OUT + "fig3-offset-map.png", dpi=300, bbox_inches="tight")

# Figure 4: sheet error by how the sheet was made and placed
groups = {("2nd", "warned"): "2nd edition:\nwarned", ("2nd", "passed"): "2nd edition:\nchecks passed", ("2nd", "rest"): "2nd edition:\nriver check\ncannot tell", ("1st", "machine"): "1st edition:\nfrom the print", ("1st", "typed or twin"): "1st edition:\ntyped or twin"}
src = {"2nd": ("blind-561", "blind-print"), "1st": ("harm-test-325", "blind-print", "blind-mixed")}
fig, a = plt.subplots(figsize=(7.0, 3.4)); rng = np.random.default_rng(1)
for i, ((ed, g), lab) in enumerate(groups.items()):
    P = A.points(src[ed]); v, fl = [], []
    for (e, sid), ps in P.items():
        if e == ed and len(ps) >= 2 and A.group(ed, sid) == g:
            v.append(float(np.median([A.size(x) for k, x in ps]))); fl.append(ed == "2nd" and A.sweep[sid].get("off", 0) > 600)
    v = np.array(v); fl = np.array(fl); x = i + rng.uniform(-.18, .18, len(v))
    a.scatter(x[~fl], v[~fl], s=14, c="k", lw=0); a.scatter(x[fl], v[fl], s=16, facecolors="none", edgecolors="k", lw=.8)
    a.plot([i - .3, i + .3], [np.median(v)] * 2, color="tab:red", lw=1.5); a.text(i, 3900, f"n={len(v)}", ha="center")
a.axhline(600, ls="--", color="0.5", lw=.8); a.set_yscale("log"); a.set_ylim(20, 5000); a.set_xticks(range(len(groups))); a.set_xticklabels(groups.values())
a.set_ylabel("sheet error (m)"); a.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT + "fig4-error-by-source.png", dpi=300, bbox_inches="tight"); print("ok")
