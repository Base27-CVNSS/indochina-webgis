"""Figure 1, bottom: how far each sheet lies from the ground, on one log scale, showing the three errors of Table 1.
Rows: the sheets measured automatically on the printed origin and after the one shift; the 17 misfiled records at their cataloged cell.
Inputs: the automatic measure (offsets after the shift; on the printed origin from auto-measure/printed_origin.py), results-numbers.json (misfiled), two records added last."""
import json, math, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "Arial", "font.size": 8})
H = Path(__file__).parent; S = H / "../../../work/placement/score/final-measure"
am = {i: r for i, r in json.loads((S / "measure.json").read_text())["sheets"].items() if r["measured"]}; auto = {i: r["error_m"] for i, r in am.items()}
after = np.array(list(auto.values())); before = np.array([r["before_m"] for r in am.values()])
mis = []
for m in json.loads((H / "results-numbers.json").read_text())["misfiled"]:
    c, f = m["catalogue"], m["frame"]; mis.append(math.hypot((c[0] + c[1] - f[0] - f[1]) / 2, (c[2] + c[3] - f[2] - f[3]) / 2) * 1000)
mis += [math.hypot(131.25 + 356.25, -725 - 525) * 1000]  # Muong Hun Xieng Hung (W)
assert len(mis) == 17
rng = np.random.default_rng(1)
f, a = plt.subplots(figsize=(6.6, 2.2))
rows = [("1. Misfiled records,\nat the cataloged cell (17)", np.array(mis)), (f"2. On the printed origin\n({len(after)} sheets)", before), (f"3. After one shift\n({len(after)} sheets)", after)]
for k, (lab, x) in enumerate(rows):
    y = 2 - k + rng.uniform(-.28, .28, len(x))
    col = np.where(x > 600, "#d95f02", "#5a6b7b") if k else np.full(len(x), "#b2182b")
    a.scatter(x, y, s=5 if k else 14, c=col, alpha=.55 if k else .9, lw=0)
    if k: a.plot([np.median(x)] * 2, [2 - k - .36, 2 - k + .36], c="k", lw=1.2)
a.set_yticks([2, 1, 0], [r[0] for r in rows]); a.set_xscale("log"); a.set_xlim(8, 3e6); a.set_ylim(-.6, 2.6)
a.set_xticks([10, 100, 1e3, 1e4, 1e5, 1e6], ["10 m", "100 m", "1 km", "10 km", "100 km", "1,000 km"])
a.axvline(9, c="#1b9e77", ls=":", lw=1); a.text(10, -.45, "corners: 9 m", color="#1b9e77", fontsize=7, va="center")
a.axvline(600, c="#d95f02", ls="--", lw=.8); a.text(640, -.5, "600 m", color="#d95f02", fontsize=7)
kw = dict(fontsize=7, va="center")
a.annotate("wrong origin: the whole\nseries 505 m west", (np.median(before), 1.33), (2.2e3, 1.45), arrowprops=dict(arrowstyle="-", lw=.6), **kw)
a.annotate("displaced content:\n{} over 600 m".format((after > 600).sum()), (1.9e3, .2), (1.6e4, .35), arrowprops=dict(arrowstyle="-", lw=.6), **kw)
a.text(3e4, 2.42, "wrong cell: 37.5–78 km, one 1,340 km", **kw)
a.set_xlabel("Distance from the ground (median per sheet); for misfiled records, from the cataloged cell to the true cell")
for s in ("top", "right"): a.spines[s].set_visible(False)
f.tight_layout(rect=(0, 0, 1, .87)); f.text(.012, .975, "All measured sheets on one scale", fontsize=9.5, fontweight="bold", va="top")
f.text(.012, .9, "Each dot is one sheet; black bars, medians", fontsize=8, va="top")
f.savefig(H / "figures/fig-spread.png", dpi=300)
from PIL import Image
top = Image.open(H / "figures/fig-three-errors.png").convert("RGB"); bot = Image.open(H / "figures/fig-spread.png").convert("RGB")
bot = bot.resize((top.width, round(bot.height * top.width / bot.width)))
out = Image.new("RGB", (top.width, top.height + bot.height), "white"); out.paste(top, (0, 0)); out.paste(bot, (0, top.height)); out.save(H / "figures/fig-three-errors-scale.png", dpi=(300, 300)); print("median before", round(np.median(before)), "after", round(np.median(after)))
