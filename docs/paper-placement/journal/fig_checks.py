"""Figure 5 of the article: how the result is checked for each error. Local pictures only. Environment as in work/placement/score/ground.py."""
import contextlib, io, sys; sys.argv = ["x", "none"]
from pathlib import Path
import numpy as np, geopandas as gpd
with contextlib.redirect_stdout(io.StringIO()): import fig_series as F
import ground as Q
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
N, B, RT, ndi = Q.N, Q.B, Q.RT, Q.ndi; _, lines, box, pics = Q.RS.load(); H = Path(__file__).parent; plt.rcParams.update({"font.family": "Arial", "font.size": 7.5}); PINK, RED, BLUE, GRAY = "#d600aa", "#c53030", "#2b6cb0", "#718096"
import csv, json, rasterio
REL = ("Sam Neua (W)", np.array([-1900., 9800.]), 3500); PT = ("Ya Li (E)", "2nd", "blind-561", 2, 2000)      # the examples: sheet and window
from rasterio.windows import from_bounds
from vma_place import cut
KH = next(i for i in N.edge if i.startswith("5923ac6c")); fig, A = plt.subplots(3, 3, figsize=(6.6, 6.1))
clean = lambda a: (a.set_xticks([]), a.set_yticks([])); head = lambda a, t: a.set_title(t, loc="left", fontsize=7.5, pad=3); arrow = lambda a, p, q, c="k": a.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color=c, lw=1.3, shrinkA=0, shrinkB=0), zorder=6)

def frame_of(i):
    W = Q.ann_of(i)["items"][0]["target"]["source"]["width"]; f = N.points[i]; p = np.array([x["pixel"] for x in f], float); g = RT.bonne(np.array([x["lonlat"] for x in f], float)); return W, p, g
def old(a, i, C, H_, move=(0., 0.), px=6):
    """The scan of sheet i as placed (moved by `move` meters), H_ meters up and down from C."""
    w, h = int(2.8 * H_ / px), int(2 * H_ / px); X, Y = np.meshgrid(-1.4 * H_ + px * np.arange(w), H_ - px * np.arange(h)); G = np.c_[X.ravel(), Y.ravel()] - move; W, p, g = frame_of(i); T = np.linalg.lstsq(np.c_[(g - C) / 1e4, np.ones(len(g))], p, rcond=None)[0]
    pic = Image.open(pics[i]).convert("RGB"); k = pic.width / W; z = np.asarray(pic); q = np.c_[G / 1e4, np.ones(len(G))] @ T; a.imshow(np.stack([ndi.map_coordinates(z[..., c], [q[:, 1] * k, q[:, 0] * k], order=1, cval=255) for c in range(3)], 1).reshape(h, w, 3), extent=(-1.4 * H_, 1.4 * H_, -H_, H_), interpolation="antialiased"); box_(a, H_)
def box_(a, H_): a.set_xlim(-1.4 * H_, 1.4 * H_); a.set_ylim(-H_, H_); clean(a)
def bar(a, H_, km): x = -1.32 * H_; a.add_patch(Rectangle((x - .03 * H_, -.97 * H_), km * 1000 + .06 * H_, .27 * H_, fc="white", ec="none", zorder=5)); a.plot([x, x + km * 1000], [-.9 * H_] * 2, "k", lw=2, zorder=6); a.text(x + km * 500, -.86 * H_, f"{km} km", ha="center", va="bottom", fontsize=6.5, zorder=6)
def water(a, C, H_):
    for m in np.where((box[:, 0] < C[0] + 1.4 * H_) & (box[:, 2] > C[0] - 1.4 * H_) & (box[:, 1] < C[1] + H_) & (box[:, 3] > C[1] - H_))[0]: l = lines[m] - C; a.plot(l[:, 0], l[:, 1], color=PINK, lw=1.4)
def shade(a, i, C, H_, px=15):
    """The elevation model, lit from the northwest."""
    _, _, g = frame_of(i); ll = np.array([x["lonlat"] for x in N.points[i]], float); u = (g - C) / 1e4; quad = lambda u: np.c_[u, u ** 2, u[:, :1] * u[:, 1:], np.ones(len(u))]; geo = np.linalg.lstsq(quad(u), ll, rcond=None)[0]
    w, h = int(2.8 * H_ / px), int(2 * H_ / px); X, Y = np.meshgrid(-1.4 * H_ + px * np.arange(w), H_ - px * np.arange(h)); l = quad(np.c_[X.ravel(), Y.ravel()] / 1e4) @ geo
    with rasterio.open(Q.RC.MAIN / "dem-glo30/all.vrt") as f: W = from_bounds(l[:, 0].min() - .01, l[:, 1].min() - .01, l[:, 0].max() + .01, l[:, 1].max() + .01, f.transform).round_offsets().round_lengths(); e = f.read(1, window=W, boundless=True, fill_value=0).astype(np.float32); T = f.window_transform(W)
    z = ndi.gaussian_filter(ndi.map_coordinates(e, [(l[:, 1] - T.f) / T.e - .5, (l[:, 0] - T.c) / T.a - .5], order=1, mode="nearest").reshape(h, w), 1); a.imshow(matplotlib.colors.LightSource(315, 45).hillshade(z, vert_exag=1.5, dx=px, dy=px), cmap="gray", extent=(-1.4 * H_, 1.4 * H_, -H_, H_)); box_(a, H_)
def target(a, xy, c, R_=1500):
    a.axhline(0, color="#cbd5e0", lw=.7); a.axvline(0, color="#cbd5e0", lw=.7); a.add_patch(plt.Circle((0, 0), 600, fc="none", ec=GRAY, ls="--", lw=.8)); a.scatter(xy[:, 0], xy[:, 1], s=5, color=c, alpha=.55, lw=0, zorder=3); a.plot(0, 0, "+k", ms=9, mew=1.4, zorder=5)
    out = int(((abs(xy[:, 0]) > 1.4 * R_) | (abs(xy[:, 1]) > R_)).sum()); box_(a, R_); a.text(425, -425, "600 m", fontsize=6.5, color=GRAY, va="top"); a.text(-1.36 * R_, .95 * R_, f"{len(xy)} sheets", va="top"); a.text(1.36 * R_, -.95 * R_, f"{out} beyond the panel", ha="right", fontsize=6.5, color=GRAY); print(len(xy), "outside", out, "median", np.median(xy, 0).round())

# 1 the cell: errors planted on purpose
a = A[0, 0]; a.set_xlim(-3.5, 3.5); a.set_ylim(-2.5, 2.5); clean(a); head(a, "Incorrect cells assigned")
for x in range(-2, 3):
    for y in (-1, 0, 1): t = x == y == 0; a.add_patch(Rectangle((x - .5, 1.35 * y - .675), 1, 1.35, fc="#bee3f8" if t else "#fed7d7", ec=BLUE if t else RED, lw=1.6 if t else .7, zorder=3 if t else 2)); a.text(x, 1.35 * y, "true" if t else "×", ha="center", va="center", color="k" if t else RED, zorder=4)
a = A[0, 1]; L = lambda m: N.L("2nd", m, KH); s = L("strips")["cuts"]["print_top"]; pic = np.asarray(cut.picture(KH, s)); b = s["box"]; head(a, "Printed values as read"); rows = []
for r in [r for _, r in sorted({r["value"]: r for r in L("grades")["longitude"]}.items())][:3]: x = int(r["x"] - b[0]); rows.append((pic[:, max(0, x - 260):x + 260], r["value"]))
n = min(z.shape[1] for z, _ in rows); hh = rows[0][0].shape[0]; gap = 25; H0 = len(rows) * hh + (len(rows) - 1) * gap; a.set_xlim(-n * .1, n * 2.35); a.set_ylim(H0 * 1.12, -H0 * .12); clean(a)
for k, (z, v) in enumerate(rows): y = k * (hh + gap); a.imshow(z[:, :n], extent=(0, n, y + hh, y), aspect="auto", zorder=2); a.text(n * 1.1, y + hh / 2, f"reads {v:.2f}", va="center")
a = A[0, 2]; pl = [("Catalog altered", 0, BLUE), ("Printed values altered", 11, RED)]; head(a, "Sheets accepting an incorrect cell")
NP = len(N.placed)      # sheets placed automatically by the run
for k, (t, v, c) in enumerate(pl): a.barh(1 - k, NP, color="#edf2f7", height=.42); a.barh(1 - k, v, color=c, height=.42); a.text(0, 1.3 - k, t, va="bottom"); a.text(NP / 2, 1 - k, f"{v} of {NP}", ha="center", va="center", fontweight="bold")
a.set_xlim(-30, 554); a.set_ylim(-.5, 1.75); clean(a)
# 2 the origin: drawn relief against the elevation model
D = list(json.loads((N.REPO / "work/placement/score/final-measure/apart.json").read_text())["offsets"]["hills"].values())      # map minus ground, on the printed origin
RELIEF, AT = next(i for i in N.edge if N.name[i] == REL[0] and N.ed[i] == "2nd"), REL[1]; _, p, g = frame_of(RELIEF); C = g.mean(0) + AT; K = REL[2]
old(A[1, 0], RELIEF, C, K, (-F.N.MOVE[0], -F.N.MOVE[1])); head(A[1, 0], "Relief drawn on the sheet"); bar(A[1, 0], K, 1); shade(A[1, 1], RELIEF, C, K); head(A[1, 1], "Relief in the elevation model")
[(a.axhline(0, color="k", lw=.7, ls=":"), a.axvline(0, color="k", lw=.7, ls=":")) for a in A[1, :2]]; target(A[1, 2], np.array(D), RED); head(A[1, 2], "Offsets share one direction"); 
# 3 the content: a point located blind
i = next(i for i in N.edge if N.name[i] == PT[0] and N.ed[i] == PT[1]); q = json.loads((N.REPO / f"work/indochine-100k/{PT[2]}/points.json").read_text())["sheets"][i]["pairs"][PT[3]]; o = RT.bonne(B.warp(Q.ann_of(i))(np.array([q["pixel"]], float)))[0]; now = RT.bonne(np.array([[q["modern"][1], q["modern"][0]]]))[0]; C = (o + now) / 2; K = PT[4]; e = o - C; m = now - C; print("example error", np.hypot(*(o - now)).round())
old(A[2, 0], i, C, K); A[2, 0].plot(*e, "o", ms=11, mfc="none", mec=BLUE, mew=1.8); head(A[2, 0], "Point selected on the sheet"); bar(A[2, 0], K, 1)
a = A[2, 1]; a.set_facecolor("#f7fafc"); water(a, C, K); box_(a, K); a.plot(*m, "o", ms=11, mfc="none", mec="k", mew=1.8, zorder=7); a.plot(*e, "o", ms=11, mfc="none", mec=BLUE, mew=1.8, zorder=7); arrow(a, m, e); head(a, "Same point on the ground")
R3 = [r for r in csv.DictReader((H / "ground-points.tsv").open(), delimiter="\t") if r["error_m"]]; W = np.array([[float(r["east_m"]), float(r["north_m"])] for r in R3]); target(A[2, 2], W, BLUE); head(A[2, 2], "Offsets that remain")
import region; so = np.array([r["edge"] == "single" and region.S(r["sheet"]) for r in R3]); print("southern single", so.sum()); A[2, 2].scatter(*W[so].T, s=6, color="#dd6b20", lw=0, zorder=4)
[a.set_box_aspect(1 / 1.4) for a in A.flat]; fig.tight_layout(h_pad=2.1, w_pad=.7, rect=(0, 0, 1, .965))
for r, t in enumerate(("Error 1. Wrong cell: deliberate errors", "Error 2. Wrong origin: relief matching", "Error 3. Displaced content: check points")): p = A[r, 0].get_position(); fig.text(p.x0, p.y1 + .03, t, fontsize=9, fontweight="bold", va="bottom")
fig.savefig(H / "figures/fig-checks.png", dpi=300)
