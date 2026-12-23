"""Module 4, check, double sheets: the frame from the km printed at the corners, the catalogue only as a claim to
check.
Rule: docs/research/double-print-build.md.

A number stands level or turned beside a corner. Three orders are in use:
  axes    level = the east or west edge, turned = the north or south edge; counted from the survey's axes, no sign
          printed
  turned  level = the north or south edge, turned = the east or west edge; counted the same way, no sign printed
  grid    level = the north or south edge, turned = the east or west edge; counted from a false origin, 700 and 1000
          km"""

from __future__ import annotations
import json
from itertools import product
from pathlib import Path
from . import cut, open_side
from .paths import resolve
from .shape import HIGH, ORIGIN, SHIFT, WIDE, ellipsoid, height_over_width, projection, sides, uneven
from .store import Sheet

FAR = 950.0  # km: no sheet lies further than this from the survey's axes
W, H = WIDE, HIGH  # one cell
SCANS = (1.0, 0.593)  # scan resolutions met, against the usual one (the third, 1.03, is inside the 6% below)


def edges(numbers: list, order: str) -> dict:
    """{edge: [values]} from [(corner, level, km)]."""
    out: dict = {"west": [], "east": [], "south": [], "north": []}
    for c, level, v in numbers:
        x = level == (order == "axes")
        out[("west" if "W" in c else "east") if x else ("north" if "N" in c else "south")].append(v)
    return out


def axis(lo: list, hi: list, size: float, order: str, origin: float, cell: float = 0.0, snap: float = 0.0) -> list:
    """Signed (low, high, both read) of one axis. lo, hi: the values at its west or south, and its east or north edge.
    size: km the shape asks for, used where one edge was not read. That edge moves to the nearest cell line (a multiple
    of cell) when within snap km of it (docs/research/edge-snap-2026-12-21.md); a read edge never moves."""
    on = lambda v: m if snap and abs(v - (m := round(v / cell) * cell)) <= snap else v
    signs = (1,) if order == "grid" else (1, -1)
    put = lambda v, s: v - origin if order == "grid" else s * v
    out = set()
    if lo and hi:
        for s, t in product(signs, signs):
            a, b = put(lo[0], s), put(hi[0], t)
            if a < b:
                out.add((a + 0.0, b + 0.0, True))
    elif lo:
        out = {(put(lo[0], s) + 0.0, on(put(lo[0], s) + size) + 0.0, False) for s in signs}
    elif hi:
        out = {(on(put(hi[0], s) - size) + 0.0, put(hi[0], s) + 0.0, False) for s in signs}
    return sorted(out)


def frames(numbers: list, wide: float, tall: float, within: float = 0.01, snap: float = 0.0) -> list[dict]:
    """Every frame (x0, x1, y0, y1) that all the numbers allow and the shape fits. wide: km of width per km of
    height, over that of one cell,
    from the corners in pixels. tall: km of height at the usual scan resolution; it keeps out a frame of the right
    shape at twice the size."""
    out = []
    for order in ("axes", "turned", "grid"):
        if order != "grid" and any(v > FAR for _, _, v in numbers):
            continue
        e = edges(numbers, order)
        if any(len(set(v)) > 1 for v in e.values()) or not (e["west"] or e["east"]) or not (e["south"] or e["north"]):
            continue
        for y0, y1, yb in axis(e["south"], e["north"], H, order, ORIGIN[1], H, snap):
            if not any(abs(tall / r / (y1 - y0) - 1) <= 0.06 for r in SCANS):
                continue
            for x0, x1, xb in axis(
                e["west"],
                e["east"],
                round(wide * W * (y1 - y0) / H, 1) if abs(wide - 1) > within else W * (y1 - y0) / H,
                order,
                ORIGIN[0],
                W,
                snap,
            ):
                if abs((x1 - x0) / W / ((y1 - y0) / H) / wide - 1) <= within + (snap / (x1 - x0) if not xb else 0):
                    out.append({"frame_km": [x0, x1, y0, y1], "order": order, "read": {"x": xb, "y": yb}})
    return out


def agrees(f: list, cell: list | None) -> bool:
    """The frame is the catalogue's cell, or holds it and goes further on one side only (taller and wider sheets)."""
    return (
        bool(cell)
        and f[0] <= cell[0] + 1
        and f[1] >= cell[1] - 1
        and f[2] <= cell[2] + 1
        and f[3] >= cell[3] - 1
        and sum(abs(a - b) >= 1 for a, b in zip(f, cell)) <= 1
    )


def _settle(
    numbers: list, wide: float, tall: float, cell: list | None, boxes: int, within: float
) -> tuple[dict | None, str]:
    F = frames(numbers, wide, tall, within)
    if not F:
        return None, "numbers do not make a frame of this shape"
    same = [f for f in F if agrees(f["frame_km"], cell)]
    if len({tuple(f["frame_km"]) for f in same}) == 1:
        return same[0], "print and catalogue"
    full = len({(c, l) for c, l, _ in numbers}) == 2 * boxes
    whole = [f for f in F if f["read"]["x"] and f["read"]["y"]]  # size, place and sign all from the print
    if len({tuple(f["frame_km"]) for f in F}) == 1 and whole and (full or not cell):
        return whole[0], "print against the catalogue" if cell else "print alone"
    near = [
        f
        for f in F
        if cell and abs(f["frame_km"][0] - cell[0]) <= 2 * W + 1 and abs(f["frame_km"][2] - cell[2]) <= H + 1
    ]  # filed one sheet off: it only says which side of the axis
    clear = cell and all(abs(f["frame_km"][0] - cell[0]) > 4 * W for f in F if f not in near)
    if full and clear and len({tuple(f["frame_km"]) for f in near}) == 1:
        return near[0], "print against the catalogue"
    return None, "print and catalogue differ" if cell else "the print leaves a choice"


def want(number: tuple, frame: list, order: str) -> float:
    """What a frame has where this number stands."""
    c, level, _ = number
    x = level == (order == "axes")
    v = frame[(0 if "W" in c else 1) if x else (3 if "N" in c else 2)]
    return v + ORIGIN[0 if x else 1] if order == "grid" else abs(v)


def slip(number: tuple, f: dict) -> bool:
    """The number left out is one digit away from what the frame has there: one changed, lost or added."""
    a, b = (
        f"{n:g}" for n in sorted((number[2], want(number, f["frame_km"], f["order"])), key=lambda n: len(f"{n:g}"))
    )
    if len(a) == len(b):
        return sum(i != j for i, j in zip(a, b)) == 1
    return len(b) == len(a) + 1 and any(b[:i] + b[i + 1 :] == a for i in range(len(b)))


def settle(
    numbers: list, wide: float, tall: float, cell: list | None, boxes: int, within: float = 0.01
) -> tuple[dict | None, str]:
    """(frame, how) or (None, why not). numbers: [(corner, level, km)]. cell: the catalogue's (x0, x1, y0, y1).
    boxes: how many corner boxes
    the sheet prints. One number may be misread: left out, the others must still settle one frame, and no other
    choice of number another."""
    if not numbers:
        return None, "no number read"
    f, how = _settle(numbers, wide, tall, cell, boxes, within)
    if f or len(numbers) < 4 or frames(numbers, wide, tall, within):
        return f, how  # only where the numbers cannot all be right
    out = {}
    for k in range(len(numbers)):
        g, h = _settle(numbers[:k] + numbers[k + 1 :], wide, tall, cell, boxes, within)
        if g and (len(numbers) >= 7 or h == "print and catalogue" and slip(numbers[k], g)):
            out[tuple(g["frame_km"])] = (g, f"{h}, one number left out: {numbers[k]}")
    return next(iter(out.values())) if len(out) == 1 else (None, how)


# --- the module ---
CELLS: dict = {}
INV = None


def setup(settings: dict):
    global INV
    from pyproj import Transformer

    cut.tools()
    CELLS.update(json.loads(Path(resolve(settings["cells"])).read_text())["cells"])
    INV = Transformer.from_crs(projection(False), ellipsoid(), always_xy=True)


def one(s: Sheet):
    """The frame on the ground, the survey's origin put right by SHIFT as in `place`, and why not, if not.
    Signals as in `decide`; S22 and S23 are this module's."""
    g = s.settings
    if not g["on"]:
        return None, "no method for this edge"
    c, found, open_ = s.get("cut")["answer"], s.get("corners")["answer"], s.get("type")["answer"]["open"]
    q = {k: v["px"] for k, v in found.items()}
    _, _, l, r, *_ = sides(q)
    why = []
    if any(v["why"].startswith("none") for v in found.values()):
        why.append("S3 corner declined")
    if any(min(x, y, c["scan"][0] - x, c["scan"][1] - y) < g["cut_px"] for x, y in q.values()):
        why.append("S8 scan cut")
    if uneven(q, g["sides"], g["skew"]):
        why.append("S10 opposite sides")
    for a in open_side.corners(open_):
        w = c["cuts"][f"window_{a}"]
        at = cut.picture(s.id, w), a, q[a][0] - w["box"][0], q[a][1] - w["box"][1]
        if open_side.past(*at) >= open_side.PAST * open_side.size(l, r) and open_side.goes_on(*at) > open_side.ENDS:
            why.append(f"S22 frame line runs past the corner: {a}")
    numbers = [(n["corner"], n["level"], n["km"]) for n in s.get("box_numbers")["answer"] if n["km"] is not None]
    f, how = settle(
        numbers,
        g["shape"] * (H / W) / height_over_width(q),
        (l + r) / 2 / g["px_per_km"],
        CELLS.get(s.id),
        2 if len(open_) == 1 else 4,
    )
    if not f:
        why.append(f"S23 {how}")
    x0, x1, y0, y1 = f["frame_km"] if f else (0,) * 4
    ground = {"NW": (x0, y1), "NE": (x1, y1), "SE": (x1, y0), "SW": (x0, y0)}
    gcps = (
        [
            {
                "pixel": q[k_],
                "lonlat": [round(float(v), 6) for v in INV.transform(x * 1000 + SHIFT[0], y * 1000 + SHIFT[1])],
            }
            for k_, (x, y) in ground.items()
        ]
        if f
        else []
    )
    return {"frame": f, "how": how, "gcps": gcps, "signals": why}, "; ".join(why) or None
