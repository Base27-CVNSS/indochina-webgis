"""The last step, after a sheet is accepted: the position that is published. Rule and marks: docs/research/joins-2026-12-21.md.

An affine fit leaves a remainder at the corners of a warped scan, so neighbours do not meet. Here each corner is tied to its own corner
of the grid. No decision uses this: a witness must see the remainder that this step takes away."""

from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from .grid import TO_DEGREES
from .paths import resolve
from .shape import CORNERS, ORIGIN, PUBLISHED as SHIFT

PUBLISHED_SHIFT = SHIFT

HALF, NEAR = 0.5, 0.15  # km: every printed edge is a multiple of HALF; a measured edge within NEAR of one goes to it


def corrected(sheet: str, q: dict) -> dict:
    """The corners, with those put right by a look."""
    fix = json.loads(Path(resolve("REPO/work/placement/inputs/final-corrections.json")).read_text())["corners"].get(sheet, {})
    for c, v in fix.items():
        assert max(abs(a - b) for a, b in zip(q[c], v["was"])) < 0.6, f"{sheet} {c}: the run no longer has the corner that was corrected"
    return {**q, **{c: v["px"] for c, v in fix.items()}}


def on_half_km(frame: list) -> list[float]:
    """Edges measured in pixels, put on the half kilometre."""
    return [m if abs(v - (m := round(v / HALF) * HALF)) <= NEAR else v for v in frame]


def tied(q: dict, frame: list) -> list[dict]:
    """Nine control points. frame: km from the survey's axes (west, east, south, north)."""
    x0, x1, y0, y1 = (1000 * (v + o) for v, o in zip(frame, (ORIGIN[0], ORIGIN[0], ORIGIN[1], ORIGIN[1])))
    u, v = (a.ravel()[:, None] for a in np.meshgrid([0, 0.5, 1], [0, 0.5, 1]))
    mean = lambda p: (1 - u) * (1 - v) * p[0] + u * (1 - v) * p[1] + u * v * p[2] + (1 - u) * v * p[3]
    px = mean(np.array([q[c] for c in CORNERS], float))
    km = mean(np.array([[x0, y1], [x1, y1], [x1, y0], [x0, y0]], float))
    lon, lat = TO_DEGREES.transform(km[:, 0], km[:, 1])
    lon, lat = lon + SHIFT[0] / (111320 * np.cos(np.radians(lat))), lat + SHIFT[1] / 110574
    return [
        {"pixel": [round(float(a), 1) for a in p], "lonlat": [round(float(a), 7), round(float(b), 7)]}
        for p, a, b in zip(px, lon, lat)
    ]


def position(sheet: str, q: dict, frame: list, degree_lines: bool = False) -> tuple[dict, list, list[dict]]:
    """(corners, frame, nine control points) as published."""
    q, f = corrected(sheet, q), list(frame) if degree_lines else on_half_km(frame)
    return q, f, tied(q, f)
