"""The frame from the print on the 120 double sheets that now use the catalogue (docs/research/double-print-120.md). Writes nothing.

    VMA_MAIN=... PYTHONPATH=work/placement python3 work/placement/score/own_print_2nd.py"""
import json, math, re, statistics
from collections import Counter
import numpy as np
from vma_place import modules, own_print as O, store
from vma_place.paths import REPO
from vma_place.scale import height_over_width, sides

ref = {v["sheet"]: v["gcps"] for v in json.loads((REPO / "work/placement/runs/indochine-100k/2026-12-16-corpus-o/indochine-100k-2nd/routing.json").read_text())["placed"].values()}
E = modules.edition("2nd"); S = E["modules"]; ids = [i for i in modules.sheets(E, None) if store.load("2nd", "type", i)["answer"]["type"] == "double"]; assert len(ids) == 120
g = {**S["all"]["own_print"], **S["edition"]["own_print"]}; O.setup(g)


def far(ga, gb) -> float:
    """The largest gap in m between two placements, at the corners of both (as in deviation.py)."""
    f = [np.linalg.lstsq(np.array([[*x["pixel"], 1] for x in p], float), np.array([x["lonlat"] for x in p]), rcond=None)[0] for p in (ga, gb)]
    P = np.array([[*x["pixel"], 1] for x in [*ga, *gb]], float); d = P @ f[0] - P @ f[1]; lat = math.radians(float((P @ f[0])[:, 1].mean()))
    return float(np.hypot(d[:, 0] * 111320 * math.cos(lat), d[:, 1] * 110574).max())


def gcps(frame, q):
    x0, x1, y0, y1 = frame
    return [{"pixel": q[c], "lonlat": O.INV.transform(x * 1000 + O.SHIFT[0], y * 1000 + O.SHIFT[1])} for c, (x, y) in {"NW": (x0, y1), "NE": (x1, y1), "SE": (x1, y0), "SW": (x0, y0)}.items()]


n, how, why, dist, extra, clash, wrong, plants = Counter(), Counter(), Counter(), [], [], [], [], 0
for i in ids:
    a, now = store.load("2nd", "own_print", i)["answer"], store.load("2nd", "decide", i)["answer"]; new, was = not a["signals"], not now["signals"]; name = now["name"]
    d = round(far(a["gcps"], ref[i])) if a["gcps"] and i in ref else None; n["placed"] += new; n["placed now"] += was; n["gained"] += new and not was; n["lost"] += was and not new
    if new: how[a["how"].split(",")[0]] += 1; dist.append((d, name, i[:8]))
    else: why.update({re.match(r"S\d+ ?\D*", w)[0].split(":")[0].strip() for w in a["signals"]})
    if new and was and far(a["gcps"], now["gcps"]) > 1000: clash.append((name, i[:8]))
    if new and not was: extra.append((name, i[:8], a["how"], f"{d} m", sorted({w.split(" ")[0] for w in now["signals"]}), f"{round(far(a['gcps'], now['gcps'])) if now['gcps'] else None} m from the catalogue's place"))
    q = {k: v["px"] for k, v in store.load("2nd", "corners", i)["answer"].items()}; _, _, l, r, _, _ = sides(q); cell = O.CELLS[i]; stops = [w for w in a["signals"] if not w.startswith("S23")]
    numbers = [(b["corner"], b["level"], b["km"]) for b in store.load("2nd", "box_numbers", i)["answer"] if b["km"] is not None]
    arg = (g["shape"] * (O.H / O.W) / height_over_width(q), (l + r) / 2 / g["px_per_km"]); boxes = 2 if len(store.load("2nd", "type", i)["answer"]["open"]) == 1 else 4
    for dx in (-37.5, 0, 37.5):
        for dy in (-50, 0, 50):
            if not (dx or dy) or stops or i not in ref: continue
            plants += 1; f, h = O.settle(numbers, *arg, [cell[0] + dx, cell[1] + dx, cell[2] + dy, cell[3] + dy], boxes)
            if f and (m := far(gcps(f["frame_km"], q), ref[i])) > 1000: wrong.append((name, i[:8], dx, dy, h, f["frame_km"], round(m)))
got = [x for x in dist if x[0] is not None]; over = [x for x in got if x[0] > 100]
print("120 sheets:", dict(n)); print("how:", dict(how)); print("stops:", dict(why))
print(f"RIGHT {'met' if not over else 'FAIL'}: {len(got) - len(over)} of {len(got)} within 100 m, median {statistics.median(x[0] for x in got) if got else None} m; over: {over}")
print(f"SAFE {'met' if not wrong else 'FAIL'}: {len(wrong)} wrong of {plants} planted cells", *wrong, sep="\n  ")
print(f"ENOUGH {'met' if n['placed'] >= 93 else 'not met'}: {n['placed']} placed, 93 needed")
second = [x for x in extra if set(x[4]) <= {"S12", "S20"}]; print(f"as a second route: {len(second)} more (5 needed); another frame than now: {clash}"); print("gained:", *extra, sep="\n  ")
