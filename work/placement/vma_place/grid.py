"""The printed grid: from a sheet's corners and its frame in km to longitude and latitude.

The facts of the series (projection, cell, origin) are in profiles/series.json."""

from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from pyproj import Transformer
from .paths import resolve
from .shape import CORNERS, HIGH, SHIFT, WIDE, ellipsoid, projection, sides

TO_DEGREES = Transformer.from_crs(projection(True), ellipsoid(), always_xy=True)
TO_MERCATOR = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
SCAN = json.loads(Path(resolve("REPO/work/placement/inputs/scan-scale-561.json")).read_text())["scan_m_per_px"]
SCALE = (
    SCAN[0] * WIDE / 37.692,
    SCAN[1] * HIGH / 50.196,
)  # ground m per scan px across and down, from the usual sheets
ODD = 0.025  # a side this far from one cell's is not usual


def load_cells() -> dict:
    """{sheet: the catalogue's cell, with the sheet's name}"""
    return {r["sheet"]: r for r in json.loads(Path(resolve("W/grid-cells-561.json")).read_text())["rows"]}


def measured_frame(cell: dict, q: dict, scale: tuple) -> tuple[tuple, str]:
    """(x0, x1, y0, y1) km, and the rule that set it. A sheet of the usual size fills its cell; a longer or wider one
    is
    measured in pixels, and the catalogue says on which side it goes on."""
    x0, y0 = cell["x_left"], cell["y_bottom"]
    x1, y1 = x0 + WIDE, y0 + HIGH
    top, _, left, *_ = sides(q)
    w, h = top * scale[0] / 1000, left * scale[1] / 1000
    odd_w, odd_h = abs(w / WIDE - 1) > ODD, abs(h / HIGH - 1) > ODD
    if not odd_w and not odd_h:
        return (x0, x1, y0, y1), "standard cell"
    east, north = cell["centre_off_km"]
    if odd_w:
        x0, x1 = (x0, x0 + w) if east > 1 else (x1 - w, x1)
    if odd_h:
        y0, y1 = (y0, y0 + h) if north > 1 else (y1 - h, y1)
    return (x0, x1, y0, y1), "long frame: side from the stored record"


def to_ground(q: dict, frame: tuple):
    """A function from scan px to (longitude, latitude): the best affine fit of the corners to the frame, then the
    projection."""
    x0, x1, y0, y1 = frame
    px = np.array([q[c] for c in CORNERS], float)
    km = np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]]) * 1000
    fit = np.linalg.lstsq(np.c_[px, np.ones(4)], km, rcond=None)[0]

    def ground(p):
        m = np.c_[p, np.ones(len(p))] @ fit
        lon, lat = TO_DEGREES.transform(m[:, 0], m[:, 1])
        return np.c_[lon + SHIFT[0] / (111320 * np.cos(np.radians(lat))), lat + SHIFT[1] / 110574]

    return ground


def nine_points(ground, q: dict) -> tuple:
    """Nine control points (3 x 3), their places on the ground, and the largest gap (m) between the exact placement
    and
    the order-2 polynomial a map viewer draws through them."""
    P = np.array([q[c] for c in CORNERS], float)

    def inside(n):
        u, v = [x.ravel()[:, None] for x in np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))]
        return (1 - u) * (1 - v) * P[0] + u * (1 - v) * P[1] + u * v * P[2] + (1 - u) * v * P[3]

    def basis(g):
        x, y = ((g - P.mean(0)) / 5000).T
        return np.c_[np.ones(len(g)), x, y, x * x, x * y, y * y]

    nine = inside(3)
    ll = ground(nine)
    warp = np.linalg.lstsq(basis(nine), np.c_[TO_MERCATOR.transform(ll[:, 0], ll[:, 1])], rcond=None)[0]
    g = inside(11)
    exact = ground(g)
    ex, ey = TO_MERCATOR.transform(exact[:, 0], exact[:, 1])
    drawn = basis(g) @ warp
    gap = np.hypot(drawn[:, 0] - ex, drawn[:, 1] - ey) * np.cos(np.radians(exact[:, 1]))
    return nine, ll, float(gap.max())
