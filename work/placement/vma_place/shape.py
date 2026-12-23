"""What a sheet is: the units its print uses, the size of a cell, and its shape from four corners in pixels."""

from __future__ import annotations
import json
from pathlib import Path
import numpy as np

CORNERS = ("NW", "NE", "SE", "SW")
SERIES = json.loads((Path(__file__).resolve().parent / "profiles/series.json").read_text())
PARIS, GRADE = SERIES["paris_deg"], SERIES["grade_deg"]  # degrees: the meridian of Paris, one grade
WIDE, HIGH = SERIES["cell_km"]  # km of one cell
FIRST = SERIES["first_column_km"]  # the west edge of column 0
ORIGIN = tuple(SERIES["false_origin_km"])  # what the printed grid adds east and north
PUBLISHED = tuple(SERIES["published_shift_m"])  # the same for the published positions, measured after the run
SHIFT = tuple(SERIES["shift_m"])  # m east, north: puts the survey's origin right


def projection(false_origin: bool) -> str:
    """The map projection, for pyproj; km counted from the false origin, or from the survey's axes."""
    p = SERIES["projection"]
    x, y = (round(1000 * v) for v in ORIGIN) if false_origin else (0, 0)
    lon = p["lon_0_grades_from_paris"] * GRADE + PARIS
    return (
        f"+proj={p['proj']} +lat_1={p['lat_1']} +lon_0={lon} +x_0={x} +y_0={y} +ellps={p['ellps']} +units=m +no_defs"
    )


def ellipsoid() -> str:
    return f"+proj=longlat +ellps={SERIES['projection']['ellps']} +no_defs"


def sides(q: dict) -> list[float]:
    """top, bottom, left, right, and the two diagonals, in px."""
    p = {c: np.array(v, float) for c, v in q.items()}
    pairs = (("NW", "NE"), ("SW", "SE"), ("NW", "SW"), ("NE", "SE"), ("NW", "SE"), ("NE", "SW"))
    return [float(np.linalg.norm(p[a] - p[b])) for a, b in pairs]


def height_over_width(q: dict) -> float:
    t, b, l, r, *_ = sides(q)
    return ((l + r) / 2) / ((t + b) / 2)


def uneven(q: dict, side: float, skew: float) -> bool:
    """Is this no frame? One wrong corner changes a side. side: how far two opposite sides may differ, as a share; skew: the
    two diagonals, which differ on a leaning sheet too, and the placing takes that up."""
    t, b, l, r, d1, d2 = sides(q)
    off = lambda x, y: abs(x - y) / ((x + y) / 2)
    return max(off(t, b), off(l, r)) > side or off(d1, d2) > skew
