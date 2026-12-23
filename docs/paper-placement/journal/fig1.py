"""Figure 1 of the article: how a sheet is placed, and the three errors that a good fit hides. Local pictures only. Environment as in work/placement/score/ground.py."""
import contextlib, io, sys; sys.argv = ["x", "none"]
from pathlib import Path
import numpy as np, geopandas as gpd
with contextlib.redirect_stdout(io.StringIO()): import fig_series as F
import ground as Q
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
N, B, RT, ndi = Q.N, Q.B, Q.RT, Q.ndi; _, lines, box, pics = Q.RS.load(); plt.rcParams.update({"font.family": "Arial", "font.size": 7.5}); PINK, RED, BLUE, GRAY = "#d600aa", "#c53030", "#2b6cb0", "#718096"
HP, HD = "59b7ab12-6586-4aec-9e3a-55b5fb6624de", "a5e4cf58-266f-4f43-bcc3-a6e9b517fc53"; KH = next(i for i in N.edge if i.startswith("5923ac6c")); pics[HD] = str(N.REPO / f"work/indochine-100k/blind-spread/pictures/{HD}.jpg")
HD2 = [i for i in N.edge if N.name[i] in ("Haut-Donnaï (E)", "Haut-Donnaï (W)")]
W = 1.85  # width of a panel over its height
fig, A = plt.subplots(4, 3, figsize=(6.6, 6.35)); clean = lambda a: (a.set_xticks([]), a.set_yticks([])); head = lambda a, t: a.set_title(t, loc="left", fontsize=7.5, pad=3)

def among(a, i, frame, ed, half, others=True):
    """Sheet i on the cell `frame`, over the sheets around it, in kilometers of the grid."""
    cx, cy = (frame[0] + frame[1]) / 2, (frame[2] + frame[3]) / 2; a.set_facecolor("#f1f1ee")
    for j in [j for j in N.edge if N.ed[j] == ed and j != i and j in N.frame] * others + [i]:
        x0, x1, y0, y1 = F.extent(frame if j == i else N.frame[j])
        if x0 < cx + half * W and x1 > cx - half * W and y0 < cy + half and y1 > cy - half:
            a.imshow(F.inside(j, round((x1 - x0) * 10), round((y1 - y0) * 10)), extent=(x0, x1, y0, y1), zorder=1 + 2 * (j == i), alpha=1 if j == i else .75, interpolation="antialiased"); a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=RED if j == i else "white", lw=1.3 if j == i else .4, zorder=4 if j == i else 2))
    a.set_xlim(cx - half * W, cx + half * W); a.set_ylim(cy - half, cy + half); a.set_aspect("equal"); clean(a)

def ground(a, ids, C, H, move=(0., 0.), px=10, bar=2):
    """Sheets as placed (moved by `move` meters), under today's water; C the center, H half the height in meters."""
    w, h = int(2 * W * H / px), int(2 * H / px); X, Y = np.meshgrid(-W * H + px * np.arange(w), H - px * np.arange(h)); G = np.c_[X.ravel(), Y.ravel()] + C - move; im = np.full((w * h, 3), 255, np.uint8)
    for i in ids:
        wide = Q.ann_of(i)["items"][0]["target"]["source"]["width"]; f = N.points[i]; p = np.array([x["pixel"] for x in f], float); g = RT.bonne(np.array([x["lonlat"] for x in f], float)); u = (g - C) / 1e4
        T = np.linalg.lstsq(np.c_[u, np.ones(len(u))], p, rcond=None)[0]; pic = Image.open(pics[i]).convert("RGB"); k = pic.width / wide; z = np.asarray(pic); q = np.c_[(G - C) / 1e4, np.ones(len(G))] @ T; ok = (q > p.min(0)).all(1) & (q < p.max(0)).all(1)
        im[ok] = np.stack([ndi.map_coordinates(z[..., c], [q[ok, 1] * k, q[ok, 0] * k], order=1) for c in range(3)], 1)
    a.imshow(im.reshape(h, w, 3), extent=(-W * H, W * H, -H, H), interpolation="antialiased")
    for m in np.where((box[:, 0] < C[0] + W * H) & (box[:, 2] > C[0] - W * H) & (box[:, 1] < C[1] + H) & (box[:, 3] > C[1] - H))[0]: l = lines[m] - C; a.plot(l[:, 0], l[:, 1], color=PINK, lw=1.1)
    a.set_xlim(-W * H, W * H); a.set_ylim(-H, H); clean(a); x = -(W - .08) * H; a.add_patch(Rectangle((x - .03 * H, -.97 * H), bar * 1000 + .06 * H, .27 * H, fc="white", ec="none", zorder=5)); a.plot([x, x + bar * 1000], [-.9 * H] * 2, "k", lw=2, zorder=6); a.text(x + bar * 500, -.86 * H, f"{bar} km", ha="center", va="bottom", fontsize=6.5, zorder=6)

def grid(a, title):
    a.set_xlim(0, 7); a.set_ylim(0, 5); clean(a); head(a, title)
    for x in np.arange(.5, 7, 1.5): a.plot([x, x], [0, 5], color="#cbd5e0", lw=.7, zorder=0)
    for y in (.5, 2.5, 4.5): a.plot([0, 7], [y, y], color="#cbd5e0", lw=.7, zorder=0)
arrow = lambda a, p, q, c="k": a.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color=c, lw=1.3), zorder=6)

# how a sheet is placed
a = A[0, 0]; im, sx, sy = F.small(HP); a.imshow(im); q = N.corner[HP]; a.scatter([q[c][0] * sx for c in q], [q[c][1] * sy for c in q], s=28, fc="none", ec=RED, lw=1.5); w, h = im.size; a.set_xlim(w / 2 - W / 2 * h, w / 2 + W / 2 * h); clean(a); head(a, "Locate the map corners")
a = A[0, 1]; ne = gpd.read_file(__import__("os").environ.get("NATURAL_EARTH") or Path.home() / "Work/Data/natural-earth/ne_50m_admin_0_countries.zip"); ne = ne[ne["ADMIN"].isin(["Vietnam", "Laos", "Cambodia", "Thailand", "China", "Myanmar", "Malaysia"])].clip((94, 6, 114, 26)).to_crs(F.projection(False)); ne.geometry.affine_transform([.001, 0, 0, .001, 0, 0]).plot(ax=a, color="#f1f1ee", edgecolor="#a0aec0", lw=.4)
for i in N.edge:
    if N.ed[i] == "2nd" and i in N.frame: x0, x1, y0, y1 = F.extent(N.frame[i]); a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec="#a0aec0", lw=.3))
x0, x1, y0, y1 = F.extent(N.frame[HP]); a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=RED, ec=RED, lw=1, zorder=5)); a.set_xlim(80 - 457 * W, 80 + 457 * W); a.set_ylim(-200, 714); a.set_aspect("equal"); clean(a); head(a, "Identify the grid cell")
among(A[0, 2], HP, N.frame[HP], "2nd", 50); head(A[0, 2], "Fit the map to the cell")
# 1 wrong cell
a = A[1, 0]; grid(a, "Sheet cataloged in the wrong cell"); a.add_patch(Rectangle((3.5, .5), 1.5, 2, fc="#bee3f8", ec=BLUE, lw=1.3)); a.add_patch(Rectangle((.5, .5), 1.5, 2, fc="#fed7d7", ec=RED, lw=1.3)); arrow(a, (3.5, 1.5), (2, 1.5)); a.text(4.25, 1.5, "true", ha="center", va="center"); a.text(1.25, 1.5, "cataloged", ha="center", va="center"); a.text(3.5, 3.5, "The frame fits both cells", ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1.5))
among(A[1, 1], KH, F.CELLS["2nd"][KH], "2nd", 34); head(A[1, 1], "Cataloged cell: river interrupted"); among(A[1, 2], KH, N.frame[KH], "2nd", 34); head(A[1, 2], "Printed cell: river continuous")
# 2 wrong origin
a = A[2, 0]; grid(a, "Whole grid displaced")
for x in (.5, 2, 3.5):
    for y in (.5, 2.5): a.add_patch(Rectangle((x + .8, y), 1.5, 2, fc="none", ec=BLUE, lw=1, ls="--")); a.add_patch(Rectangle((x, y), 1.5, 2, fc="#fed7d766", ec=RED, lw=1))
for y in (1.5, 3.5): arrow(a, (5, y), (5.8, y))
a.text(2.75, 2.5, "Adjacent sheets still join", ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1.5), zorder=7)
b = [1715, 5582, 353, 357]; C = RT.bonne(B.warp(Q.ann_of(HP))(np.array([[b[0] + b[2] / 2, b[1] + b[3] / 2]])))[0]
ground(A[2, 1], [HP], C, 1700, (-F.N.MOVE[0], -F.N.MOVE[1]), 3, 1); head(A[2, 1], "Printed origin"); ground(A[2, 2], [HP], C, 1700, px=3, bar=1); head(A[2, 2], f"Shifted {F.N.MOVE[0]:.0f} m east, {-F.N.MOVE[1]:.0f} m south")
# 3 displaced content
a = A[3, 0]; grid(a, "Content displaced, frame correct"); a.add_patch(Rectangle((2, .5), 3, 4, fc="white", ec=BLUE, lw=1.6)); t = np.linspace(2, 5, 80); r = 2.9 + .35 * np.sin(4 * t) + .15 * np.sin(9 * t); a.plot(t, r, color=PINK, lw=1.6); a.plot(t, r - 1.25, color="#2c5282", lw=1.6); arrow(a, (3.5, 2.9), (3.5, 1.9)); a.text(3.5, 3.75, "modern", ha="center", color=PINK); a.text(3.5, .75, "as drawn", ha="center", color="#2c5282")
C = RT.bonne(B.warp(Q.ann_of(HD))(np.array([[8686.3, 4404.0]])))[0] + np.array([-5500, 2500])
ground(A[3, 1], [HD], C, 6000, px=10); head(A[3, 1], "First edition, 1911"); ground(A[3, 2], HD2, C, 6000, px=10); head(A[3, 2], "Second edition, 1953")
[a.set_box_aspect(1 / W) for a in A.flat]; fig.tight_layout(h_pad=1.7, w_pad=.7, rect=(0, 0, 1, .975))
for r, t in enumerate(("Placement of a sheet", "Error 1. Wrong cell", "Error 2. Wrong origin", "Error 3. Displaced content")): p = A[r, 0].get_position(); fig.text(p.x0, p.y1 + .022, t, fontsize=9, fontweight="bold", va="bottom")
fig.savefig(Path(__file__).parent / "figures/fig-three-errors.png", dpi=300)
