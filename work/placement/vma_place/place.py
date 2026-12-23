"""Module 4, check, first step: put the sheet on the ground, from its corners and the catalogue's cell. The checks
then test this placement."""

from __future__ import annotations
from collections import Counter
from . import grid
from .shape import HIGH, WIDE, height_over_width
from .store import Sheet

CELLS: dict = {}
PRINTED, USUAL, WHOLE = (
    "long frame: as printed at the corners",
    "usual sheet by its shape",
    "whole sheet by its shape",
)


def setup(settings: dict):
    CELLS.update(grid.load_cells())


def by_shape(wide: float | None, cell: tuple, east: bool) -> tuple | None:
    """The frame of a sheet with the shape of one cell, or of two side by side, whatever the scan's resolution. wide:
    the sheet's
    width over that of one cell, if it is as high as one. east: a wider sheet reaches east of its cell (catalogue)."""
    x, y = cell
    if wide is None:
        return None
    if abs(1 / wide - 1) <= 0.01:
        return (x, x + WIDE, y, y + HIGH), USUAL
    if abs(2 / wide - 1) <= 0.01:
        return ((x, x + 2 * WIDE, y, y + HIGH) if east else (x - WIDE, x + WIDE, y, y + HIGH)), WHOLE
    return None


def printed_frame(km: dict | None, q: dict, shape: float, within: float) -> tuple | None:
    """(x0, x1, y0, y1) from the km printed at the corners, if all four are read and they fit the sheet's shape in
    pixels."""
    e = [(km or {}).get(k) for k in ("west", "east", "south", "north")]
    if None in e or e[0] >= e[1] or e[2] >= e[3]:
        return None
    fits = abs(height_over_width(q) / (shape * (e[3] - e[2]) / (e[1] - e[0])) - 1) <= within
    return tuple(e) if fits else None


def choose_frame(cell: dict, q: dict, scale: list, printed: tuple | None, wide: float | None) -> tuple[tuple, str]:
    """A size measured in pixels is the last resort: the printed km come first, then the shape."""
    f, rule = grid.measured_frame(cell, q, scale)
    if rule == "standard cell":
        return f, rule
    if printed and all(min(abs(f[i] - printed[i]), abs(f[i + 1] - printed[i + 1])) <= 0.5 for i in (0, 2)):
        return printed, PRINTED
    return by_shape(wide, (cell["x_left"], cell["y_bottom"]), cell["centre_off_km"][0] > 1) or (f, rule)


def place(cell: dict, q: dict, scale: list, printed: tuple | None = None, wide: float | None = None) -> dict:
    """Nine control points and the frame."""
    frame, rule = choose_frame(cell, q, scale, printed, wide)
    nine, ll, gap = grid.nine_points(grid.to_ground(q, frame), q)
    gcps = [
        {"pixel": [round(float(v)) for v in px], "lonlat": [round(float(a), 6) for a in p]} for px, p in zip(nine, ll)
    ]
    return {"rule": rule, "frame_km": [round(float(v), 2) for v in frame], "gcps": gcps, "warp_gap_m": round(gap, 1)}


def width(q: dict, shape: float) -> float:
    """The sheet's width over that of one cell, if it is as high as one."""
    return shape * (HIGH / WIDE) / height_over_width(q)


def one(s: Sheet):
    q = {c: v["px"] for c, v in s.get("corners")["answer"].items()}
    edition = s.get("scale", "series")["answer"]
    shape, cell = edition["shape"], CELLS[s.id]
    wide = width(q, shape) if s.settings["by_shape"] else None
    printed = printed_frame(s.get("corner_km")["answer"], q, shape, s.settings["printed_shape"])
    twice = Counter(c["name"] for c in CELLS.values())[cell["name"]] > 1
    placed = place(cell, q, edition["scale_km"], printed, wide)
    return {"printed_frame": printed, "name": cell["name"], "name_twice": twice, **placed}, None
