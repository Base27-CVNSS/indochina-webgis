"""Which cell does the print name? Every grade and km value read beside the frame votes for the cells where it would
stand there.
No expected value is used. Rule: docs/research/cell-from-print-both.md."""

from __future__ import annotations
import re
import numpy as np
from .grid import TO_DEGREES
from .shape import FIRST, GRADE, HIGH, PARIS, WIDE

NEAR_GRADE, NEAR_KM = 0.015, 0.6  # how close a value must lie to its place
COLUMNS, ROWS = range(-2, 34), range(-2, 38)  # wider than the series


def km_values(texts: dict | None) -> dict:
    """The km numbers (520, 1590, 512K5, 1600K) among the text beside the frame: {axis: [(value, x, y)]}."""
    out: dict = {}
    for axis, pieces in (texts or {}).items():
        for p in pieces or []:
            for t, b in zip(p["texts"]["lines"], p["texts"]["boxes"]):
                m = re.fullmatch(r"(\d{2,4})(?:([Kk%])(5?))?", t.strip().replace(" ", "").rstrip(".°'"))
                if not m:
                    continue
                v = int(m[1]) + (0.5 if m[3] else 0)
                if v > 1850 or (not m[2] and v % 10):
                    continue
                out.setdefault(axis, []).append((v, p["x"] + (b[0] + b[2]) / 2, p["y"] + (b[1] + b[3]) / 2))
    return out


def votes(q: dict, grades: dict, texts: dict | None) -> list[tuple]:
    """[(votes, on longitude, on latitude, x_left, y_bottom)], most votes first."""
    P = np.array([q[c] for c in ("NW", "NE", "SE", "SW")], float)
    U = np.array([(0, HIGH), (WIDE, HIGH), (WIDE, 0), (0, 0)], float)
    fit = np.linalg.lstsq(np.c_[P, np.ones(4)], U, rcond=None)[0]
    top, left = (q["NW"][1] + q["NE"][1]) / 2, (q["NW"][0] + q["SW"][0]) / 2
    on_side = lambda axis, x, y: (x, top) if axis == "longitude" else (left, y)

    best: dict = {}  # one reading of each value: the clearest
    for axis in ("longitude", "latitude"):
        for r in grades.get(axis) or []:  # None: the strip is blank
            if r["margin"] > best.get((axis, r["value"]), {"margin": -1})["margin"]:
                best[axis, r["value"]] = r
    read = [("grade", axis, v, on_side(axis, r["x"], r["y"])) for (axis, v), r in best.items()]
    km = {}  # the pieces overlap: one number read twice counts once
    for axis, values in km_values(texts).items():
        for v, x, y in values:
            km[axis, round(v, 1), round((x if axis == "longitude" else y) / 100)] = (
                "km",
                axis,
                v,
                on_side(axis, x, y),
            )
    read += list(km.values())
    if not read:
        return []

    at = np.array([[*p, 1] for *_, p in read]) @ fit  # km from the cell's lower left corner
    out = []
    for k in COLUMNS:
        for m in ROWS:
            x, y = FIRST + WIDE * k + at[:, 0], HIGH * m + at[:, 1]
            lon, lat = TO_DEGREES.transform(x * 1000, y * 1000)
            hit: dict = {"longitude": set(), "latitude": set()}
            for i, (kind, axis, v, _) in enumerate(read):
                east = axis == "longitude"
                here = (x[i] if east else y[i]) if kind == "km" else (lon[i] - PARIS if east else lat[i]) / GRADE
                if abs(here - v) <= (NEAR_KM if kind == "km" else NEAR_GRADE):
                    hit[axis].add((kind, v))
            a, b = len(hit["longitude"]), len(hit["latitude"])
            if a + b:
                out.append((a + b, a, b, FIRST + WIDE * k, HIGH * m))
    return sorted(out, reverse=True)


def printed_cell(q: dict, grades: dict, texts: dict | None) -> list | None:
    """The cell that two values or more on each axis name, two votes ahead of any other."""
    v = votes(q, grades, texts)
    good = [c for c in v if c[1] >= 2 and c[2] >= 2]
    if not good or any(good[0][0] - c[0] < 2 for c in v if c != good[0]):
        return None
    return [float(x) for x in good[0][3:]]
