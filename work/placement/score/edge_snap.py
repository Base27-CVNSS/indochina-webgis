"""Does snapping an unprinted edge to the cell lines help? (rule: docs/research/edge-snap-2026-12-21.md). On the sheets whose
km numbers give both edges of an axis: hide one edge's numbers, rebuild, compare with the print. Reads a run; writes nothing.

    VMA_MAIN=... PYTHONPATH=work/placement TRAIN_PYTHON work/placement/score/edge_snap.py [RUN]"""
import json, sys
from collections import Counter
from pathlib import Path
from vma_place import modules, own_print, place, store
from vma_place.paths import REPO
from vma_place.shape import sides

RUN = REPO / "work/placement/runs" / (sys.argv[1] if sys.argv[1:] else "modules-2026-12-21-a"); store.ROOT, store.UNDER = RUN / "results", None
rd = lambda p: json.loads(Path(p).read_text()); NAME = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]
EDGE = {l.split("\t")[0]: l.split("\t")[2] for l in (RUN / "sheets.tsv").read_text().splitlines()[1:]}
OUT = {"Phu - Gia", "Phan - Rang (W)", "Phan Rang (W)"}; SNAP = 0.5; L = lambda ed, m, i: store.load(ed, m, i)


def side(c: str, level: bool, order: str) -> str:
    x = level == (order == "axes")
    return ("west" if "W" in c else "east") if x else ("north" if "N" in c else "south")


rows, n_sheets = [], 0
for ed in ("1st", "2nd"):
    E = modules.edition(ed)["modules"]; g = {**E["all"]["verdict"], **E["edition"]["verdict"]}
    for p in sorted((store.ROOT / ed / "verdict").glob("*.json")):
        i = p.stem; v = rd(p)
        if v["declined"] or NAME.get(i) in OUT: continue
        f = v["answer"]["frame"]; f = f["frame_km"] if isinstance(f, dict) else f
        n = [(b["corner"], b["level"], b["km"]) for b in L(ed, "box_numbers", i)["answer"] or [] if b["km"] is not None]
        if not n: continue
        q = {c: x["px"] for c, x in L(ed, "corners", i)["answer"].items()}; _, _, left, right, *_ = sides(q)
        shape = L(ed, "scale", "series")["answer"]["shape"] if "ticks" in g["witnesses"] else g["pixel_shape"]
        wide, tall = place.width(q, shape), (left + right) / 2 / g["tall"]
        full = [F for F in own_print.frames(n, wide, tall, g["shape"]) if all(abs(a - b) <= 0.05 for a, b in zip(F["frame_km"], f))]
        if not full: continue
        F = full[0]; used = False
        for ax, (lo, hi), k in (("x", ("west", "east"), (0, 1)), ("y", ("south", "north"), (2, 3))):
            if not F["read"][ax]: continue
            for hide, at in ((lo, k[0]), (hi, k[1])):
                m = [t for t in n if side(t[0], t[1], F["order"]) != hide]; got = {}
                for name, s in (("off", 0.0), ("on", SNAP)):
                    R = [G["frame_km"] for G in own_print.frames(m, wide, tall, g["shape"], s) if G["order"] == F["order"]
                         and all(abs(G["frame_km"][j] - f[j]) <= 0.05 for j in range(4) if j != at)]
                    got[name] = min((abs(r[at] - f[at]) for r in R), default=None)
                rows.append({"sheet": i, "name": NAME.get(i), "edition": ed, "edge": EDGE[i], "hidden": hide, "printed": f[at], **got}); used = True
        n_sheets += used

ok = lambda d, t: d is not None and d <= t
a = sum(ok(r["off"], 0.05) for r in rows); b = sum(ok(r["on"], 0.05) for r in rows)
harm = [r for r in rows if ok(r["off"], 0.1) and not ok(r["on"], 0.1)]
moved = [r for r in rows if r["off"] != r["on"]]
print(f"{len(rows)} hidden edges on {n_sheets} sheets")
print(f"1. within 0.05 km of the print: without the snap {a}, with it {b} -> {'met' if b >= a else 'MISSED'}")
print(f"2. no harm: {len(harm)} made worse -> {'met' if not harm else 'MISSED'}", [(r['name'], r['hidden'], r['off'], r['on']) for r in harm])
print("3. moved by the snap:", len(moved), dict(Counter(r["edge"] for r in moved)))
for r in moved: print(f"   {r['edition']} {r['edge']:6} {r['name'] or r['sheet'][:8]:28} {r['hidden']:5} printed {r['printed']:8} off {r['off']} on {r['on']}")
lost = Counter((r["off"] is None, r["on"] is None) for r in rows); print("no frame rebuilt (without, with):", dict(lost))
print("off by edge type, without / with the snap:", {e: (sum(ok(r['off'], .05) for r in rows if r['edge'] == e), sum(ok(r['on'], .05) for r in rows if r['edge'] == e), sum(r['edge'] == e for r in rows)) for e in ("single", "double", "odd")})
