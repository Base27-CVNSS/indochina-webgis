"""The two numbers of a placement that come from the whole edition, not from one sheet.

scale_km  ground m per scan px (across, down), carried over from the rough corners to the found ones through the
          median usual sheet
shape     height over width in px, over the same on the ground: the median of the usual sheets (for S11b)"""

from __future__ import annotations
import numpy as np
from . import grid
from .shape import HIGH, WIDE, height_over_width, sides
from .store import Sheet


def setup(settings: dict):
    pass


def usual_size(corners: dict) -> tuple:
    """Median width and height in px of the sheets of usual size, and how many they are."""
    v = np.array([[(t + b) / 2, (l + r) / 2] for t, b, l, r, *_ in map(sides, corners.values())])
    usual = [abs(v[:, i] * grid.SCAN[i] / (km * 1000) - 1) <= grid.ODD for i, km in enumerate((WIDE, HIGH))]
    return np.median(v[usual[0] & usual[1]], axis=0), int((usual[0] & usual[1]).sum())


def one(s: Sheet):
    cells = grid.load_cells()
    found = {i: {c: v["px"] for c, v in s.get("corners", i)["answer"].items()} for i in s.ids}
    rough = {i: s.get("cut", i)["answer"]["rough"] for i in s.ids}
    (w0, h0), _ = usual_size(rough)
    (w1, h1), n = usual_size(found)
    scale = (grid.SCALE[0] * w0 / w1, grid.SCALE[1] * h0 / h1)
    shapes = []
    for i, q in found.items():
        x0, x1, y0, y1 = [round(float(v), 2) for v in grid.measured_frame(cells[i], q, scale)[0]]
        ratio = (y1 - y0) / (x1 - x0)
        if abs(ratio - HIGH / WIDE) < 1e-6:
            shapes.append(height_over_width(q) / ratio)
    answer = {"scale_km": [float(v) for v in scale], "shape": float(np.median(shapes))}
    return {**answer, "median_px": [float(w1), float(h1)], "standard_sheets": n}, None
