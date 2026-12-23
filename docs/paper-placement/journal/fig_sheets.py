"""Section 3 draft: what the sheets look like. Writes figures/fig-sheet-types and figures/fig-sheet-sizes, and prints the numbers of the section.
  VMA_MAIN=~/Work/Projects/vma-fresh-run/main PYTHONPATH=work/placement python3 docs/paper-placement/journal/fig_sheets.py
Labels: module `type` (work/placement/MODULES.md). Frame sizes in px: the rough corners of each run, both editions alike."""
import json, statistics as st
from collections import Counter
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from vma_place import cut, modules
from vma_place.shape import sides
plt.rcParams.update({"font.family": "Arial", "font.size": 8}); OUT = Path(__file__).parent / "figures"
import csv
RUN = Path(__file__).parents[3] / "work/placement/runs/modules-2026-12-23-a"      # the final run; its second look first, and the edges of its table
def L(ed, m, i): return next(json.loads(p.read_text()) for b in ("second-look", "results") if (p := RUN / b / ed / m / f"{i}.json").exists())["answer"]
EDGE = {r["sheet"]: r["edge_checked"] for r in csv.DictReader((RUN / "sheets.tsv").open(), delimiter="\t")}; R = []; TWICE = json.loads((Path(__file__).parents[3] / "work/placement/inputs/duplicates.json").read_text())["sheets"]
for ed in ("1st", "2nd"):
    for i in modules.sheets(modules.edition(ed), None):
        if i in TWICE: continue
        a = L(ed, "type", i); t, b, l, r, *_ = sides(L(ed, "cut", i)["rough"])
        R.append(dict(ed=ed, id=i, edge=EDGE[i], layout="broken" if a["broken"] else "open" if a["open"] else "plain", size=(a["size"] or {}).get("group") or "not measured", w=(t + b) / 2, h=(l + r) / 2))

# the panel: one row for each kind of edge; a whole sheet, its corner in detail, and the irregular cases
from PIL import Image
IMG = Path(__file__).parents[3] / "work/indochine-100k/corner-finder/img"
P = [("Single edge (235 records)", [("2nd", "18cf8ecc", None, "(a) Whole sheet"), ("2nd", "18cf8ecc", "NE", "(b) Corner of (a)"), ("2nd", "8de9e954", None, "(c) Map with a tab"), ("2nd", "99adde4f", None, "(d) Map with a tab")]),
     ("Double edge (339 records)", [("2nd", "9c3b2401", None, "(e) Whole sheet"), ("2nd", "9c3b2401", "NE", "(f) Corner of (e)"), ("1st", "683dad2d", "NE", "(g) Open side"), ("2nd", "a43b9aba", None, "(h) Frame with steps")]),
     ("Odd (5 records)", [("1st", "130371ca", None, "(i) Map runs past frame"), ("1st", "130371ca", (1740, 420, 600, 600), "(j) End of frame in (i)"), ("1st", "46410e03", None, "(k) Thin line only"), ("1st", "a5e4cf58", None, "(l) Covers two cells")])]
f, A = plt.subplots(3, 4, figsize=(6.6, 5.9)); f.subplots_adjust(left=.01, right=.99, top=.93, bottom=.0, hspace=.22, wspace=.06)
for row, (head, cells) in zip(A, P):
    for a, (ed, i, c, t) in zip(row, cells):
        i = modules.sheets(modules.edition(ed), i)[0]; a.set_title(t, fontsize=7.5, loc="left", pad=3); a.set_xticks([]); a.set_yticks([])
        if isinstance(c, tuple): cut.tools(); a.imshow(cut.V.fetch_crop_level0(cut.BASE + i, *c, c[2])); continue      # a place of its own, from the saved tiles
        if c: a.imshow(cut.picture(i, L(ed, "cut", i)["cuts"][f"window_{c}"])); continue
        im = Image.open(IMG / f"{i}.jpg").convert("RGB"); s = max(im.size); q = Image.new("RGB", (s, s), "white"); q.paste(im, ((s - im.width) // 2, (s - im.height) // 2)); a.imshow(q); a.axis("off")
        d = next((x[2] for x in cells if x[2] and modules.sheets(modules.edition(x[0]), x[1])[0] == i), None)      # the detail of this sheet, outlined on it
        if d:
            u = L(ed, "cut", i); x, y, w, h = d if isinstance(d, tuple) else u["cuts"][f"window_{d}"]["box"]; k = im.width / u["scan"][0]; print(t, "outlined at", (x, y, w, h))
            a.add_patch(plt.Rectangle(((s - im.width) // 2 + x * k, (s - im.height) // 2 + y * k), w * k, h * k, fill=False, ec="#e11d1d", lw=1.1))
    b = row[0].get_position(); f.text(b.x0, b.y1 + .026, head, fontsize=9, fontweight="bold", va="bottom")
[f.savefig(OUT / f"fig-sheet-types.{e}", dpi=300) for e in ("pdf", "png")]; plt.close(f)

# the sizes
ok = [r for r in R if r["size"] != "not measured"]; f, A = plt.subplots(1, 2, figsize=(6.6, 3.6), sharey=True); C = {"single": "#c05621", "double": "#2b6cb0", "odd": "k"}
for a, e in zip(A, ("single", "double")):
    for high, name, x in ((50 / 37.5, "37.5 × 50 km", 6150), (50 / 75, "75 × 50 km", 9950)):
        a.axline((0, 0), slope=high, color="#a0aec0", lw=.8, ls="--", zorder=1); a.text(x, high * x, name + " ", fontsize=7, color="#4a5568", ha="right", va="bottom")
    a.annotate("scanned at\nfewer pixels", (2640, 3520), (3500, 3950), fontsize=7, arrowprops=dict(arrowstyle="-", lw=.5)); a.annotate("at 3% more", (4600, 6110), (5300, 6500), fontsize=7, arrowprops=dict(arrowstyle="-", lw=.5))
    q = [r for r in ok if r["edge"] == e]; a.scatter([r["w"] for r in q], [r["h"] for r in q], s=11, color=C[e], alpha=.55, lw=0, zorder=3)
    a.set_title(f"{e.capitalize()} edge ({len(q)})", fontsize=9, loc="left"); a.set_xlabel("frame width, px"); a.set_xlim(2000, 10000); a.set_ylim(3000, 9000); a.set_yticks(range(3000, 9001, 1000)); a.tick_params(labelleft=True); a.spines[["top", "right"]].set_visible(False)
A[0].set_ylabel("frame height, px"); f.tight_layout(); [f.savefig(OUT / f"fig-sheet-sizes.{e}", dpi=300) for e in ("pdf", "png")]

for e in ("single", "double", "odd"):
    q = [r for r in R if r["edge"] == e]; print(e, len(q), dict(Counter(r["layout"] for r in q)), "sizes", dict(Counter(r["size"] for r in q)))
    if e == "odd": break
    u = [r for r in q if r["size"] == "usual"]; mw, mh = st.median(r["w"] for r in u), st.median(r["h"] for r in u); d = lambda r: abs((r["h"] / r["w"]) / (mh / mw) - 1) * 100
    tall = [r for r in u if d(r) > 2]; u = [r for r in u if d(r) <= 2]; v = sorted(map(d, u)); z = [r["w"] / mw for r in u]         # a few "usual" sheets are in truth taller
    print(f"   usual {len(u)}, and {len(tall)} taller by {[round(d(r), 1) for r in tall]}%: median {mw:.0f} x {mh:.0f} px; shape 95% within {v[int(.95 * len(v)) - 1]:.2f}%, worst {v[-1]:.2f}%; at fewer pixels {sum(x < .98 for x in z)}, at more {sum(x > 1.02 for x in z)}",
          sorted(round(x, 3) for x in z if abs(x - 1) > .02))

(OUT.parent / "sheet-types.json").write_text(json.dumps(R))
