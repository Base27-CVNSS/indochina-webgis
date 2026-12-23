"""Module 4, check, double sheets: the corner as the inner corner of the box that holds the two km numbers. Uses no
corner finder's answer.
Rule: docs/research/km-box-corner.md."""

from __future__ import annotations
import math
from . import cut, words
from .corner_km import km
from .store import Sheet

NEAR, AWAY, DARK = (
    200,
    60,
    0.7,
)  # px between the two numbers; px from a number to its line; share of the number's length that is dark


def setup(settings: dict):
    cut.tools()
    words.reader()


def numbers(im) -> list:
    """[[x0, y0, x1, y1], text] of every km number that reads from left to right."""
    r = words.page(im)
    return [
        [b, t]
        for t, b in zip(r["lines"], r["boxes"])
        if km(t.replace("*", "K")) is not None and not t.strip().startswith("0") and b[2] - b[0] >= b[3] - b[1]
    ]


def first_line(ink, box: list, down: bool) -> float | None:
    """Row of the first dark line past a number, below or above it."""
    x0, y0, x1, y1 = box
    h = len(ink)
    m = (y0 + y1) // 2
    run = []  # from the middle of the number: its box often covers the line
    rows = range(m, min(h, y1 + AWAY)) if down else range(m, max(-1, y0 - AWAY), -1)
    for y in rows:
        if 0 <= y < h and ink[y, max(0, x0) : x1].mean() >= DARK:
            run.append(y)
        elif run:
            break
    return sum(run) / len(run) if run else None


def look(im, corner: str) -> dict | None:
    """{px: corner in the window, texts}, or None."""
    import numpy as np
    from PIL import Image

    im = im.convert("RGB")
    west, north = "W" in corner, "N" in corner
    turned = im.transpose(Image.ROTATE_270 if west else Image.ROTATE_90)
    w, h = im.size
    g = np.asarray(im.convert("L"), float)
    ink = g < np.median(g) - 45
    ink = ink | np.roll(ink, 1, 0) | np.roll(ink, 1, 1)  # a thin line may lean by a pixel
    tink = np.rot90(ink, -1 if west else 1)
    # a turned box back in the window: ROTATE_270 sends (x, y) to (h - 1 - y, x); ROTATE_90 to (y, w - 1 - x)
    back = lambda b: [b[1], h - 1 - b[2], b[3], h - 1 - b[0]] if west else [w - 1 - b[3], b[0], w - 1 - b[1], b[2]]
    mid = lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    pairs = [(math.dist(mid(a), mid(back(b))), a, b, s, t) for a, s in numbers(im) for b, t in numbers(turned)]
    for d, a, b, s, t in sorted(pairs):
        if d > NEAR:
            break
        y, v = (
            first_line(ink, a, north),
            first_line(tink, b, True),
        )  # turned upright, the map is always below its number
        if y is None or v is None:
            continue
        x = v if west else w - 1 - v
        # both numbers stand outside the map's two lines; a height printed on the map does not
        if (mid(a)[0] < x) == west and (mid(back(b))[1] < y) == north:
            return {"px": [round(float(x), 1), round(float(y), 1)], "texts": [s, t]}
    return None


def one(s: Sheet):
    if not s.settings["on"]:
        return None, None
    k = s.get("cut")["answer"]["cuts"]
    out = {}
    for c in ("NW", "NE", "SE", "SW"):
        b = k[f"window_{c}"]
        r = look(cut.picture(s.id, b), c)
        out[c] = r and {**r, "px": [round(r["px"][0] + b["box"][0], 1), round(r["px"][1] + b["box"][1], 1)]}
    return out, None
