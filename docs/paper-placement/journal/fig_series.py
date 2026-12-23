"""Figures 7, 5 and 6 of the article: every record where the run put it (fig-series), and one misfiled sheet through the steps (fig-khong),
and the flow of the records (fig-flow).
No downloads: the small pictures of the corner finder and the saved tiles. Imports results_numbers.py, which reads run f.
  VMA_MAIN=~/Work/Projects/vma-fresh-run/main PYTHONPATH=work/placement:scripts/indochine100k python3 docs/paper-placement/journal/fig_series.py"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import results_numbers as N
import numpy as np, geopandas as gpd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Patch
from matplotlib.patheffects import withStroke
from PIL import Image
from vma_place import cut
from vma_place.shape import projection
plt.rcParams.update({"font.family": "Arial", "font.size": 7.5}); OUT = Path(__file__).parent / "figures"
IMG = N.REPO / "work/indochine-100k/corner-finder/img"; BLUE, ORANGE, RED = "#2b6cb0", "#dd6b20", "#c53030"; HALO = withStroke(linewidth=2.2, foreground="white", alpha=.85)
CELLS = {e: N.rd(N.REPO / f"work/placement/inputs/catalogue-cells-{e}.json")["cells"] for e in ("1st", "2nd")}

def small(i):
    im = Image.open(IMG / f"{i}.jpg").convert("RGB"); info = N.rd(IMG / f"{i}.info.json"); return im, im.width / info["width"], im.height / info["height"]
def inside(i, w, h):
    """The map inside its four corners, as a w x h picture."""
    im, sx, sy = small(i); q = N.corner[i]; return np.asarray(im.transform((w, h), Image.QUAD, [v for c in ("NW", "SW", "SE", "NE") for v in (q[c][0] * sx, q[c][1] * sy)], Image.BICUBIC))
OUTLINE = {i: v["outline_px"] for i, v in N.rd(N.REPO / "work/placement/inputs/outlines.json").items()}      # sheets whose map runs past the four corners
def outlined(i, k):
    """The map inside its true outline at k pixels per km (clear outside it), its extent and the outline, both in km."""
    from PIL import ImageDraw
    im, sx, sy = small(i); q = N.corner[i]; f = N.frame[i]; c = ("NW", "NE", "SE", "SW"); M = np.linalg.lstsq(np.array([[*q[x], 1] for x in c]), np.array([[f["E" in x], f[2 + ("N" in x)]] for x in c]), rcond=None)[0]
    P = np.c_[np.array(OUTLINE[i], float), np.ones(len(OUTLINE[i]))] @ M; x0, y0 = P.min(0); x1, y1 = P.max(0); w, h = round((x1 - x0) * k), round((y1 - y0) * k)
    B = np.linalg.inv(np.c_[M, [0, 0, 1]].T) @ np.array([[1 / k, 0, x0], [0, -1 / k, y1], [0, 0, 1]]); pic = im.transform((w, h), Image.AFFINE, [*(B[0] * sx), *(B[1] * sy)], Image.BICUBIC).convert("RGBA")
    m = Image.new("L", (w * 4, h * 4)); ImageDraw.Draw(m).polygon([((x - x0) * k * 4, (y1 - y) * k * 4) for x, y in P], fill=255); pic.putalpha(m.resize((w, h), Image.LANCZOS)); return np.asarray(pic), (x0, x1, y0, y1), P
def extent(f): x, y = sorted(f[:2]), sorted(f[2:]); return x[0], x[1], y[0], y[1]

def series():
    ne = gpd.read_file(__import__("os").environ.get("NATURAL_EARTH") or Path.home() / "Work/Data/natural-earth/ne_50m_admin_0_countries.zip")
    ne = ne[ne["ADMIN"].isin(["Vietnam", "Laos", "Cambodia", "Thailand", "China", "Myanmar", "Malaysia"])].clip((96, 6, 112, 26)).to_crs(projection(False)); k = 1000
    f, A = plt.subplots(1, 2, figsize=(6.6, 5.35))
    for a, (e, t) in zip(A, (("1st", "(a) First edition, 1900–1947"), ("2nd", "(b) Second edition, 1947–1959"))):
        ne.geometry.affine_transform([1 / k, 0, 0, 1 / k, 0, 0]).plot(ax=a, color="#f1f1ee", edgecolor="#a0aec0", lw=.5, zorder=0); I = [i for i in N.edge if N.ed[i] == e]; n = {}
        for i in sorted(I, key=lambda i: (i in OUTLINE, i not in N.placed, i in N.how)):
            if i in OUTLINE:
                pic, ext, P = outlined(i, 6); a.imshow(pic, extent=ext, zorder=2.5, interpolation="antialiased"); g = "placed" if i in N.placed else "help"; n[g] = n.get(g, 0) + 1
                a.add_patch(Polygon(P, fc="none", ec={"placed": BLUE, "help": ORANGE}[g], lw={"placed": .25, "help": 1.1}[g], zorder=4)); continue
            if i in N.frame:
                x0, x1, y0, y1 = extent(N.frame[i]); a.imshow(inside(i, round((x1 - x0) * 3), round((y1 - y0) * 3)), extent=(x0, x1, y0, y1), zorder=1, interpolation="antialiased"); g = "placed" if i in N.placed else "help"
            else:
                z = CELLS[e].get(i) or ((N.L(e, "verdict", i) or {}).get("nearest") or {}).get("frame"); g = "left"
                if not z: print("no cell to draw:", N.name[i], N.why[i]); n["not drawn"] = n.get("not drawn", 0) + 1; continue
                i in CELLS[e] or print("drawn at the nearest claim:", N.name[i], z); x0, x1, y0, y1 = extent(z)
            n[g] = n.get(g, 0) + 1
            a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none" if g != "left" else "#ffffffcc", ec={"placed": BLUE, "help": ORANGE, "left": "k"}[g], lw={"placed": .25, "help": 1.1, "left": .8}[g], hatch="////" if g == "left" else None, zorder={"placed": 2, "help": 4, "left": 3}[g]))
        print(e, n); a.set_xlim(-560, 560); a.set_ylim(-960, 740); a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([]); a.set_title(t, loc="left", fontsize=8.5)
        a.plot([-520, -320], [-900, -900], "k", lw=1.5); a.text(-420, -885, "200 km", ha="center", va="bottom", fontsize=7)
    f.legend(handles=[Patch(fc="none", ec=BLUE, label="placed automatically"), Patch(fc="none", ec=ORANGE, lw=1.5, label="placed with operator input")], loc="lower center", ncol=2, frameon=False); f.tight_layout(rect=(0, .04, 1, 1), w_pad=.6)
    [f.savefig(OUT / f"fig-series.{x}", dpi=400, bbox_inches="tight") for x in ("png",)]; plt.close(f)

def khong():
    """Figure 4: what is read on one misfiled sheet, and what each source says of the two cells claimed for it (answers of the run: judge, edges)."""
    i = next(i for i in N.edge if i.startswith("5923ac6c")); L = lambda m: N.L("2nd", m, i); c = L("cut"); q = N.corner[i]; g = L("grades")
    f = plt.figure(figsize=(6.6, 5.5)); part = lambda y, t: f.text(.01, y, t, fontsize=9, fontweight="bold", va="bottom")
    part(.965, "1  Read the sheet"); part(.475, "2  Decide the cell"); off = lambda a, t: (a.set_xticks([]), a.set_yticks([]), a.set_title(t, loc="left", fontsize=8))
    a = f.add_axes([.01, .53, .36, .39]); w = c["cuts"]["window_NW"]; b = w["box"]; pic = np.asarray(cut.picture(i, w)); a.imshow(pic[90:]); off(a, "(a) One corner of the map"); x, y = q["NW"][0] - b[0], q["NW"][1] - b[1] - 90
    a.axvline(x, color=RED, lw=.7); a.axhline(y, color=RED, lw=.7); a.plot(x, y, "o", mfc="none", mec=RED, ms=9)
    s = L("strips")["cuts"]["print_top"]; pic = np.asarray(cut.picture(i, s)); b = s["box"]; seen = sorted({r["value"]: r for r in g["longitude"]}.values(), key=lambda r: r["value"])
    for k, r in enumerate(seen[:3]):
        a = f.add_axes([.44, .802 - k * .136, .3, .118]); x = int(r["x"] - b[0]); a.imshow(pic[:, max(0, x - 260):x + 260], aspect="auto"); a.set_xticks([]); a.set_yticks([]); a.text(1.04, .5, f"read as {r['value']:.2f}", transform=a.transAxes, va="center", fontsize=8)
        if not k: a.set_title("(b) Printed longitudes, in grades", loc="left", fontsize=8)
    a = f.add_axes([.01, .02, .4, .4]); off(a, "(c) Two cells claimed for the sheet")
    near = [j for j in N.placed if N.ed[j] == "2nd" and j != i and -190 < N.frame[j][0] < 150 and -460 < N.frame[j][2] < -240]
    for j in near: x0, x1, y0, y1 = extent(N.frame[j]); a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#edf2f7", ec="#a0aec0", lw=.6))
    cat, fr = extent(CELLS["2nd"][i]), extent(N.frame[i])
    for z, col, ls, t in ((cat, RED, "--", "from the\ncatalog"), (fr, BLUE, "-", "from the\nprint")): a.add_patch(Rectangle((z[0], z[2]), z[1] - z[0], z[3] - z[2], fc=col + "22", ec=col, lw=1.6, ls=ls, zorder=3)); a.text(sum(z[:2]) / 2, sum(z[2:]) / 2, t, color=col, ha="center", va="center", fontsize=7.5, zorder=6)
    a.annotate("", (fr[0], -290), (cat[0], -290), arrowprops=dict(arrowstyle="<->", color="k", lw=1, shrinkA=0, shrinkB=0), zorder=5); a.text((fr[0] + cat[0]) / 2, -287, "75 km", ha="center", va="bottom", fontsize=7.5)
    a.set_xlim(-100, 62); a.set_ylim(-386, -264); a.set_aspect("equal")
    # the answers, read from the run and not typed: judge (name, margin, diagram) and edges (the map at its edges)
    J = {tuple(k["frame"]): k["said"] for k in L("judge")["claims"]}; v = lambda s, *n: (lambda y, x: "supports" if y > x else "contradicts" if x > y else "no answer")(sum(s.get(m) == "agrees" for m in n), sum(s.get(m) == "objects" for m in n))
    by = {tuple(N.frame[i]): L("verdict")["by"]}; rows = []
    for name, m in (("Name", ("catalogue", "title")), ("Margin", ("grades", "ticks", "km")), ("Diagram", ("diagram",)), ("Map edges", None)):
        rows.append((name, *(("supports" if "the map at its edges" in (by.get(tuple(z)) or []) else "no answer") if m is None else v(J[tuple(z)], *m) for z in (cat, fr))))
    print("Khong evidence", rows); a = f.add_axes([.45, .02, .54, .4]); a.axis("off"); a.set(xlim=(0, 10), ylim=(0, 6.2)); a.set_title("(d) What each source says", loc="left", fontsize=8)
    INK = {"supports": "#2f855a", "contradicts": RED, "no answer": "#718096"}
    for x, t, col in ((3, "Cell from the catalog", RED), (6.7, "Cell from the print", BLUE)): a.text(x, 5.5, t, color=col, fontsize=8, fontweight="bold", va="center")
    for k, (name, *said) in enumerate(rows):
        y = 4.5 - k * .95; a.plot([0, 10], [y + .48] * 2, color="#cbd5e0", lw=.7); a.text(0, y, name, fontsize=8, va="center"); [a.text(x, y, s, color=INK[s], fontsize=8, va="center") for x, s in zip((3, 6.7), said)]
    a.plot([0, 10], [1.18] * 2, color="k", lw=.9); a.text(0, .65, "Decision", fontsize=8, fontweight="bold", va="center"); a.text(3, .65, "rejected", fontsize=8, fontweight="bold", va="center"); a.text(6.7, .65, "accepted", fontsize=8, fontweight="bold", va="center")
    f.savefig(OUT / "fig-khong.png", dpi=400, bbox_inches="tight"); plt.close(f)
def ribbon(a, x0, x1, y0, y1, h0, h1, c, al=.45):
    t = np.linspace(0, 1, 60); m = 3 * t**2 - 2 * t**3; x = x0 + (x1 - x0) * t; lo = y0 + (y1 - y0) * m; a.fill_between(x, lo, lo + h0 + (h1 - h0) * m, color=c, alpha=al, lw=0)

def flow(a, X, left, right, links, scale, gap, top, w, c, tint):
    """Two columns of (key, n) from the top down, at X[0] and X[1], n * scale high; links {(left, right): n}; tint: which end colors a band. Returns {(side, key): (bottom, top)}."""
    box, at = {}, {}; high = lambda col: sum(n for _, n in col) * scale + gap * (len(col) - 1)
    for k, col in enumerate((left, right)):
        y = top - (max(high(left), high(right)) - high(col)) / 2
        for key, n in col: at[k, key] = y; box[k, key] = (y - n * scale, y); a.add_patch(Rectangle((X[k], y - n * scale), w, n * scale, color=c[key], lw=0, zorder=3)); y -= n * scale + gap
    for u, _ in left:
        for v, _ in right:
            if n := links.get((u, v), 0) * scale: at[0, u] -= n; at[1, v] -= n; ribbon(a, X[0] + w, X[1], at[0, u], at[1, v], n, n, c[tint(u, v)], .5)
    return box

def sankey():
    from collections import Counter
    plt.rcParams.update({"mathtext.fontset": "custom", "mathtext.bf": "Arial:bold"}); DARK = "#4a5568"; num = lambda n: rf"$\mathbf{{{n}}}$"
    EDGE = {"single": "Single", "double": "Double", "odd": "Odd"}; WHY = {"corner": "Corner or frame\nin doubt", "against": "Evidence against\nthe cell", "one source": "Too few sources\nfor the cell"}
    HOW = {"corner clicks": "Placed after\ncorner clicks", "degree lines": "Placed by the\ndegree lines", "one look": "Placed after a look\nat two maps", "typed numbers": "Placed after\ntyping the numbers"}
    c = {"single": "#c05621", "double": BLUE, "odd": DARK, "placed": DARK, "stopped": "#1a202c", **dict.fromkeys(WHY, DARK), "corner clicks": "#d69e2e", "one look": "#dd6b20", "typed numbers": "#9b2c2c", "degree lines": "#2f855a"}
    out = {i: "placed" if i in N.placed else "stopped" for i in N.edge}; stop = [i for i in out if out[i] == "stopped"]; why = {i: N.kind(N.why[i]) for i in stop}; how = {i: N.how[i] for i in stop}
    count = lambda d, o: [(k, q[k]) for q in [Counter(d.values())] for k in o]; pairs = lambda d, e: Counter((d[i], e[i]) for i in e)
    f, a = plt.subplots(figsize=(6.9, 3.5)); w, X, Z = .05, (0, 1), (2.42, 3.42); mid = lambda b: sum(b) / 2
    A = flow(a, X, count(N.edge, EDGE), count(out, ("placed", "stopped")), pairs(N.edge, out), 1 / 640, .045, 1, w, c, lambda u, v: u)
    B = flow(a, Z, count(why, WHY), count(how, HOW), pairs(why, how), 1 / 56, .075, 1, w, c, lambda u, v: v)
    s0, s1 = A[1, "stopped"]; lo, hi = min(b for (k, _), (b, _) in B.items() if k == 0), max(t for (k, _), (_, t) in B.items() if k == 0)
    t = np.linspace(0, 1, 80); x = np.r_[X[1] + w + .66 * t, Z[0]]; up, dn = (np.r_[u + (v - u) * (3 * t**2 - 2 * t**3), v] for u, v in ((s1, hi), (s0, lo)))      # the zoom: opens before the labels
    a.fill_between(x, dn, up, color="#edf2f7", lw=0, zorder=0); [a.plot(x, y, color="#a0aec0", lw=.7, ls=(0, (4, 3)), zorder=1) for y in (up, dn)]
    for k, n in count(N.edge, EDGE): a.text(-.05, mid(A[0, k]), f"{EDGE[k]}  {num(n)}", ha="right", va="center")
    a.text(X[1] + w + .05, A[1, "placed"][1] - .01, f"Placed\nwithout\na person\n{num(len(N.placed))}", va="top"); a.text(X[1] + w / 2, s0 - .025, f"Stopped  {num(len(stop))}", ha="center", va="top")
    for k, n in count(why, WHY): a.text(Z[0] - .05, mid(B[0, k]), f"{WHY[k]}  {num(n)}", ha="right", va="center", linespacing=1.15)
    for k, n in count(how, HOW): a.text(Z[1] + w + .05, mid(B[1, k]), f"{HOW[k]}  {num(n)}", va="center", linespacing=1.15)
    for x, t, h in ((X[0] + w, "Kind of edge", "right"), (X[1] + w, "Result", "center"), (Z[0] + w, "Why it stopped", "right"), (Z[1], "What became of it", "left")): a.text(x, 1.07, t, ha=h, va="bottom", color="#718096", fontsize=7.5, style="italic")
    a.set_xlim(-.42, 4.3); a.set_ylim(-.08, 1.13); a.axis("off")
    f.savefig(OUT / "fig-flow.png", dpi=400, bbox_inches="tight"); f.savefig(OUT / "fig-flow.pdf", bbox_inches="tight"); print("flow", s0, s1, lo, hi)
def measured():
    """Figure 6 of the article: every record from its kind of edge to its measured error (final run, final measure, check points, sources.json)."""
    import csv
    from collections import Counter
    plt.rcParams.update({"mathtext.fontset": "custom", "mathtext.bf": "Arial:bold"}); DARK = "#4a5568"; num = lambda n: rf"$\mathbf{{{n}}}$"; H = Path(__file__).parent
    M = N.rd(N.REPO / "work/placement/score/final-measure/measure.json")["sheets"]; P = {r["sheet"]: float(r["error_m"]) for r in csv.DictReader((H / "ground-points.tsv").open(), delimiter="\t") if r["error_m"]}; open_ = set(N.rd(H / "sources.json")["not settled"])
    EDGE = {"single": "Single", "double": "Double", "odd": "Odd"}; PUT = {"placed": "Placed\nautomatically", "help": "Placed with\noperator input"}
    HOW = {"auto": "Measured\nautomatically", "hand": "Measured by hand", "open": "Not settled,\npoints disagree", "none": "No usable points"}; SIZE = {"200": "Up to 200 m", "600": "200–600 m", "far": "Over 600 m", "no": "No error given"}
    put = {i: "placed" if i in N.placed else "help" for i in N.edge}; how = {i: "auto" if M[i]["measured"] else "open" if i in open_ else "hand" if i in P else "none" for i in N.edge}
    e = {i: M[i]["error_m"] if how[i] == "auto" else P[i] for i in how if how[i] in ("auto", "hand")}; size = {i: "no" if i not in e else "200" if e[i] <= 200 else "600" if e[i] <= 600 else "far" for i in how}
    c = {"single": "#c05621", "double": BLUE, "odd": DARK, "placed": "#4a5568", "help": "#dd6b20", "auto": "#2c7a7b", "hand": "#805ad5", "open": "#a0aec0", "none": "#cbd5e0", "200": "#90cdf4", "600": "#f6ad55", "far": RED, "no": "#cbd5e0"}
    count = lambda d, o: [(k, q[k]) for q in [Counter(d.values())] for k in o]; pairs = lambda d, g: Counter((d[i], g[i]) for i in g); mid = lambda b: sum(b) / 2
    f, a = plt.subplots(figsize=(6.9, 3.5)); w, X, k, gap = .05, (0, 1.15, 2.4, 3.75), 1 / 720, .06; C = [count(N.edge, EDGE), count(put, PUT), count(how, HOW), count(size, SIZE)]; D = [N.edge, put, how, size]; LAB = [EDGE, PUT, HOW, SIZE]; box = {}
    high = lambda col: sum(n for _, n in col) * k + gap * (len(col) - 1); tall = max(map(high, C))
    for g, col in enumerate(C):      # every column is centered on the same height, and its bars are used by the bands on both sides
        y = 1 - (tall - high(col)) / 2
        for key, n in col: box[g, key] = (y - n * k, y); a.add_patch(Rectangle((X[g], y - n * k), w, n * k, color=c[key], lw=0, zorder=3)); y -= n * k + gap
    for g in range(3):
        at = {**{(0, u): box[g, u][1] for u, _ in C[g]}, **{(1, v): box[g + 1, v][1] for v, _ in C[g + 1]}}; q = pairs(D[g], D[g + 1])
        for u, _ in C[g]:
            for v, _ in C[g + 1]:
                if n := q.get((u, v), 0) * k: at[0, u] -= n; at[1, v] -= n; ribbon(a, X[g] + w, X[g + 1], at[0, u], at[1, v], n, n, c[v if g else u], .45)
    for g, col in enumerate(C):
        for key, n in col:
            if g: a.text(X[g] + w + .04, mid(box[g, key]), f"{LAB[g][key]}  {num(n)}", va="center", linespacing=1.15, zorder=5, path_effects=[HALO])
            else: a.text(-.04, mid(box[0, key]), f"{EDGE[key]}  {num(n)}", ha="right", va="center")
    for x, t, h in ((X[0] + w, "Kind of edge", "right"), (X[1], "Placement", "left"), (X[2], "Measurement", "left"), (X[3], "Error on the ground", "left")): a.text(x, 1.05, t, ha=h, va="bottom", color="#718096", fontsize=7.5, style="italic")
    a.set_xlim(-.45, 4.65); a.set_ylim(1 - tall - .04, 1.12); a.axis("off"); [f.savefig(OUT / f"fig-flow-measure.{x}", dpi=400, bbox_inches="tight") for x in ("png", "pdf")]; plt.close(f)
    for g in range(3): assert sum(n for _, n in C[g]) == 579
    print("records", C, dict(pairs(put, how)))
if __name__ == "__main__":
    F = {"series": series, "khong": khong, "sankey": sankey, "measured": measured}
    for k in sys.argv[1:] or F: F[k]()
