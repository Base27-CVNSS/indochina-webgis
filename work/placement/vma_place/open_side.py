"""The open side of a double sheet: the map ends there without a margin, and a degree line or an empty border may stand
within a few mm of its edge. Which line is the edge? A degree line goes on out into the margin; the map's edge ends at the
corner. Rule: docs/research/recover-62.md."""

from __future__ import annotations
import numpy as np

CORNERS = {"left": ("NW", "SW"), "right": ("NE", "SE")}
ACROSS = {"NW": "SW", "SW": "NW", "NE": "SE", "SE": "NE"}  # the other corner of the same side
PAST = 13  # px the top or bottom line must go on past a corner to be of interest, at the usual scan size
GOES_ON, ENDS, WHOLE = 0.8, 0.2, 0.8  # share of a line that is inked


def size(left_px: float, right_px: float) -> float:
    """The scan's size against the usual one, from the two upright sides."""
    return 0.593 if (left_px + right_px) / 2 < 4200 else 1.0


def corners(open_: list) -> tuple:
    return CORNERS[open_[0]] if len(open_) == 1 else ()


def inked(im):
    g = np.asarray(im.convert("L"), float)
    return g < np.median(g) - 45


def past(im, corner: str, x: float, y: float) -> int:
    """How many px the map's top or bottom line goes on past a corner on the open side, where it should end."""
    ink = inked(im)
    s = -1 if "W" in corner else 1
    x, y = round(x), round(y)
    n = gap = 0
    for d in range(1, 60):
        if not 0 <= x + s * d < ink.shape[1] or gap > 3:
            break
        if ink[max(y - 3, 0) : y + 4, x + s * d].any():
            n, gap = d, 0
        else:
            gap += 1
    return n


def goes_on(im, corner: str, x: float, y: float) -> float:
    """Share of the 20 to 60 px outside the corner where the upright line through it goes on into the margin."""
    ink, x, y, v = inked(im), round(x), round(y), -1 if "N" in corner else 1
    rows = [y + v * t for t in range(20, 61) if 0 <= y + v * t < ink.shape[0]]
    return float(np.mean([ink[r, max(0, x - 3) : x + 4].any() for r in rows])) if rows else 0.0


def outer(im, corner: str, x: float, y: float, lean: float, scale: float) -> int | None:
    """px from a corner on a degree line out to the map's edge, or None where the corner stands. lean: px across for each
    px down, along the side."""
    n = past(im, corner, x, y)
    if n < PAST * scale or goes_on(im, corner, x, y) < GOES_ON:
        return None
    ink, x, y = inked(im), round(x), round(y)
    s, v, whole = -1 if "W" in corner else 1, 1 if "N" in corner else -1, []
    for d in range(round(6 * scale), n + 4):  # the furthest whole line
        at = [(y + v * t, int(round(x + s * d + lean * v * t))) for t in range(8, 158)]
        hit = [
            ink[r, max(0, c - 2) : c + 3].any() for r, c in at if 0 <= r < ink.shape[0] and 0 <= c < ink.shape[1] - 3
        ]
        if hit and np.mean(hit) >= WHOLE:
            whole.append(d)
    line = [d for d in whole if whole[-1] - d <= 6]  # the line is seen from 2 px either side: its middle counts
    return round((line[0] + line[-1]) / 2) if line else None
