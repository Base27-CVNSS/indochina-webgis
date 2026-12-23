"""Figure 3 of the article: the two parts of the study. Above, how a sheet is placed; below, how each of the three errors is measured."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({"font.family": "Arial"}); OUT = Path(__file__).parent / "figures"
BLUE, RED, GRAY = "#2b6cb0", "#b03a3a", "#4a5568"
f, a = plt.subplots(figsize=(7.8, 4.95)); a.set(xlim=(-.05, 10.7), ylim=(-.05, 6.75)); a.axis("off")
def box(x, y, w, h, title, body, ec, fc, tc="k"):
    a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.08", fc=fc, ec=ec, lw=1.2, zorder=2))
    a.text(x + .13, y + h - .14, title, weight="bold", va="top", color=tc, fontsize=8.6, zorder=3); a.text(x + .13, y + h - .56, body, va="top", linespacing=1.35, fontsize=7.3, zorder=3)
def arr(*p, c="k", ls="-"):      # through the given points, head at the last
    for u, v in zip(p[:-2], p[1:-1]): a.plot(*zip(u, v), color=c, lw=1.2, ls=ls, zorder=1)
    a.annotate("", p[-1], p[-2], arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=10), zorder=5)
part = lambda y, t: a.text(0, y, t, fontsize=10, weight="bold", va="bottom")
part(6.4, "Automated placement")
box(0, 4.75, 1.35, 1.5, "Input", "scan;\ncatalog\nrecord", GRAY, "#f7fafc")
X, W, T = (1.75, 4.3, 6.85), 2.15, "#ebf4fb"
box(X[0], 4.75, W, 1.5, "1  Read the sheet", "corners of the map;\nvalues printed\naround it", BLUE, T, BLUE)
box(X[1], 4.75, W, 1.5, "2  Decide the cell", "two sources agree,\nnone contradicts,\nand the frame fits", BLUE, T, BLUE)
box(X[2], 4.75, W, 1.5, "3  Fit the map", "corners to the cell;\none shift for the\nwhole series", BLUE, T, BLUE)
box(9.4, 4.75, 1.25, 1.5, "Placed", "sheet with\na position", GRAY, "#f7fafc")
for x0, x1 in ((1.35, X[0]), (X[0] + W, X[1]), (X[1] + W, X[2]), (X[2] + W, 9.4)): arr((x0, 5.4), (x1, 5.4))
box(X[0], 3.05, X[1] + W - X[0], .95, "Operator, only if step 1 or 2 fails", "clicks corners, types values or compares two maps", RED, "#fdf2f2", RED)
for x in (X[0] + .6, X[1] + .45): arr((x, 4.75), (x, 4.0), c=RED, ls="--")
arr((X[1] + 1.3, 4.0), (X[1] + 1.3, 4.75), c=RED); a.text(X[0] + .72, 4.38, "fails", color=RED, fontsize=7.3, va="center"); a.text(X[1] + .57, 4.38, "fails", color=RED, fontsize=7.3, va="center"); a.text(X[1] + 1.4, 4.38, "same rule", color=RED, fontsize=7.3, va="center")
part(2.4, "Measurement of the error")
H = 2.25
box(0, 0, 2.3, H, "Wrong cell", "plant 14 wrong cells\non each sheet; count\nhow many are accepted", GRAY, "white")
box(2.6, 0, 2.45, H, "Wrong origin", "median offset of all\nmeasured sheets: one\nshift for the series;\nrelief alone as a check", GRAY, "white")
box(5.35, 0, 2.3, H, "Displaced content", "offset left on each\nsheet after the shift:\nits error", GRAY, "white")
a.text(5.48, .8, "check points by hand,\nonly where the measure\ngives no clear answer", color=RED, va="top", linespacing=1.35, fontsize=7.3, zorder=3)
box(7.95, 0, 2.7, H, "Automatic measure", "match the drawn rivers and\nrelief to modern data in\n12 km squares; keep the\noffsets that neighbors\nsupport", BLUE, T, BLUE)
arr((10.02, 4.75), (10.02, H))
arr((7.95, 1.1), (7.65, 1.1), c=BLUE)
arr((8.4, H), (8.4, 2.55), (3.95, 2.55), (3.95, H), c=BLUE); a.text(6.2, 2.62, "offsets", color=BLUE, fontsize=7.3, va="bottom")
arr((3.2, H), (3.2, 2.85), (7.9, 2.85), (7.9, 4.75), c=BLUE); a.text(8.0, 3.6, "shift", color=BLUE, fontsize=7.3, va="center")
[f.savefig(OUT / f"fig-method.{e}", dpi=400, bbox_inches="tight") for e in ("png", "pdf")]
