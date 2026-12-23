"""What does the sheet look like? Three labels, from the pictures alone: no list, no name, no edition, no outcome
(Tuệ, 20 Dec 2026).

edge    single  blank paper, at most degree labels, between the map and the thick outer line
        double  something framelike there: a graduated band, a second line, or corner boxes with km values
        odd     no usable frame: no outer line on the left nor on the right, and no band at most of the corners
layout  open    left or right, where that side has no outer line (half sheets meant to be joined)
        broken  left or right, where the map or a stepped frame runs out through the outer line (above and below
                stand titles and
                legends, so those two sides are not judged)
        both empty = plain
size    width and height in km and their group, from the rough corners; null when those do not make a rectangle

Settings follow `type`, which is the edge. Layout and size are measured, and choose nothing."""

from __future__ import annotations
import math
import numpy as np
from . import cut
from .store import Sheet, Waiting

NEAR, FAR, ALONG0, ALONG1 = 25, 130, 40, 250  # px outward from the corner; px along the side
DARK, FULL = 35, 0.7  # grey levels under paper; share of the strip a line must cover
FLIP = {
    "NW": (False, False),
    "NE": (False, True),
    "SW": (True, False),
    "SE": (True, True),
}  # (up-down, left-right) -> NW
SIDES = {"T": ("NW", "NE"), "B": ("SW", "SE"), "L": ("NW", "SW"), "R": ("NE", "SE")}
NAME = {"T": "top", "B": "bottom", "L": "left", "R": "right"}
ROW, OUT, IN = (
    60,
    296,
    -60,
)  # a side is read in pieces of 120 scan px, from 296 px outside the map edge to 60 px inside


def setup(settings: dict):
    cut.tools()


def lines(a):
    """Lines in one margin strip: rows = distance outward, columns = along the side."""
    paper = np.percentile(a, 75)
    d = a < paper - DARK
    d = d | np.roll(d, 1, 0) | np.roll(d, -1, 0) | np.roll(d, 2, 0) | np.roll(d, -2, 0)  # forgive a slight tilt
    full = d.mean(1) > FULL
    return int(full[0]) + int((full[1:] & ~full[:-1]).sum())


def corner_lines(c, a):
    """Lines outside the map beside one corner: above it, and left or right of it. a: its 600 px window, grey."""
    ud, lr = FLIP[c]
    a = a[::-1] if ud else a
    a = a[:, ::-1] if lr else a
    top = a[300 - FAR : 300 - NEAR, 300 + ALONG0 : 300 + ALONG1][::-1]
    left = a[300 + ALONG0 : 300 + ALONG1, 300 - FAR : 300 - NEAR][:, ::-1].T
    return [lines(top), lines(left)]


def scale(scan: list) -> float:
    """Distances below are for the usual 300 dpi scans; nine sheets were scanned at about 180."""
    return 1.0 if scan[1] >= 5000 else 0.594


def places(pictures: dict, k: float) -> list[int]:
    """Lines beside the map at 8 places, two at each corner: above or below it, then left or right of it."""
    from PIL import Image

    big = {
        c: im if k == 1 else im.resize((round(im.width / k), round(im.height / k)), Image.BILINEAR)
        for c, im in pictures.items()
    }
    mid = {
        c: im.crop((im.width // 2 - 300, im.height // 2 - 300, im.width // 2 + 300, im.height // 2 + 300))
        for c, im in big.items()
    }
    return [v for c in FLIP for v in corner_lines(c, np.asarray(mid[c].convert("L"), float))]


def side_box(k: str, q: dict, scan: list):
    """The strip along one side, or None when the rough corners leave no side to look at."""
    i = 0 if k in "LR" else 1
    a, b = (q[c] for c in SIDES[k])
    at = sorted((a[i], b[i]))
    along = sorted((a[1 - i], b[1 - i]))
    p0, p1 = (at[0] - OUT, at[1] - IN) if k in "LT" else (at[0] + IN, at[1] + OUT)
    p0, p1, s0, s1 = max(0, int(p0)), min(scan[i], int(p1)), max(0, int(along[0])), min(scan[1 - i], int(along[1]))
    if p1 - p0 < 100 or s1 - s0 < 1500:
        return None
    return [p0, s0, p1 - p0, s1 - s0] if i == 0 else [s0, p0, s1 - s0, p1 - p0]


def side(k: str, im, box: list, q: dict, f: float) -> dict:
    """outer: share of the side that has an outer line; it need not be straight.
    broken: share of the side, its ends left out, where something is drawn beyond the outer line."""
    i = 0 if k in "LR" else 1
    a, b = (q[c] for c in SIDES[k])
    a, b = sorted((a, b), key=lambda p: p[1 - i])
    g = np.asarray(im.convert("RGB"), float)
    g = g if i == 0 else g.transpose(1, 0, 2)
    n, w = g.shape[:2]
    r = np.arange(n)
    at = a[i] + (b[i] - a[i]) * r / max(1, n - 1)
    d = np.arange(IN // 2, OUT // 2)  # d: half-size px outside the map edge; f scales them
    x = np.rint((at - box[i])[:, None] / 2 + (-d * f if k in "LT" else d * f)).astype(int)
    seen = (x >= 0) & (x < w)
    g = g[r[:, None], x.clip(0, w - 1)]
    low, own = g.min(2), float(np.median(g[:, (d > 15) & (d < 60)].min(2)))  # own: how white this sheet's paper is
    white = np.zeros(seen.shape, bool)
    for j in range(0, n, ROW):
        white[j : j + ROW] = ((low[j : j + ROW] > max(247, own + 5)) & seen[j : j + ROW]).mean(0) > 0.9
    past = np.logical_or.accumulate(white & (d > 50), 1)  # the scanner's white beyond the sheet,
    for j in range(1, 7):
        past[:, :-j] |= past[:, j:].copy() & (d[:-j] > 50)  # and the shadow at the edge of the paper
    seen &= ~past
    paper = np.median(g[:, d > 65][seen[:, d > 65]], 0) if seen[:, d > 65].any() else np.array([255.0] * 3)
    grey = g.mean(2)
    m = n // ROW
    cutrow = [slice(j * ROW, (j + 1) * ROW) for j in range(m)]

    z = (d >= 65) & (d < 145)
    ink = (paper.mean() - grey > 60) & seen

    def framed(c):  # a line where the outer one belongs, or two lines 90 px apart: the corner guess can be 90 px off
        at = np.flatnonzero(ink[c].mean(0) > 0.7)
        return bool(len(at)) and (bool(z[at].any()) or at[-1] - at[0] >= 45)

    outer = float(np.mean([framed(c) for c in cutrow]))
    z = (d >= 110) & (d < 145)
    off = ((paper - g[:, z]).max(2) > 28) & seen[:, z]
    mid = range(2, m - 2)
    full = off.mean(1) > 0.8  # a row that is drawn on all the way out: colour, or a frame line
    return {
        "outer": round(outer, 3),
        "broken": round(sum(bool(full[cutrow[j]].sum() >= 3) for j in mid) / max(1, len(mid)), 3),
    }


def size(q: dict, scan: list) -> dict:
    t, b, l, r = (math.dist(*(q[c] for c in SIDES[k])) for k in "TBLR")
    if abs(t / max(b, 1) - 1) > 0.02 or abs(l / max(r, 1) - 1) > 0.02:
        return {"group": None, "ratio": None, "km": None}
    v = (t + b) / (l + r)
    px = 118.2 * scale(scan)  # px to a km
    group = next(
        n
        for top, n in (
            (0.655, "long"),
            (0.70, "narrow"),
            (0.77, "usual"),
            (0.97, "wide"),
            (1.2, "square"),
            (9, "whole"),
        )
        if v < top
    )
    return {
        "group": "large" if group == "usual" and l / px > 70 else group,
        "ratio": round(v, 3),
        "km": [round((t + b) / 2 / px, 1), round((l + r) / 2 / px, 1)],
    }


def label(n: list, sides: dict, cfg: dict) -> dict:
    """The rule: 8 places and four sides in, edge and layout out."""
    tb, lr = sum(v >= 1 for v in n[::2]), sum(v >= 1 for v in n[1::2])
    s = {k: v for k, v in sides.items() if v and k in "LR"}
    broken = [k for k in s if s[k]["broken"] >= cfg["broken"]]
    bare = [k for k in s if s[k]["outer"] < cfg["outer"]]
    edge = (
        "odd"
        if len(bare) == 2 and tb + lr < cfg["odd_below"]
        else "double"
        if tb and tb + lr >= cfg["double_from"]
        else "single"
    )
    return {"type": edge, "open": [NAME[k] for k in bare if k not in broken], "broken": [NAME[k] for k in broken]}


def one(s: Sheet):
    from PIL import Image

    a = s.get("cut")["answer"]
    k = a["cuts"]
    q = a["rough"]
    n = places({c: cut.picture(s.id, k[f"window_{c}"]) for c in FLIP}, f := scale(a["scan"]))
    cuts, sides = {}, {}
    for m in SIDES:
        b = side_box(m, q, a["scan"])
        if b is None:
            sides[m] = None
            continue
        try:
            cuts[m] = cut.cut(s.id, {m: (b, b[2] // 2)})[m]  # half size; full size where only that is saved
        except Waiting:
            cuts[m] = cut.cut(s.id, {m: (b, b[2])})[m]
        im = cut.picture(s.id, cuts[m])
        im = im if im.width == b[2] // 2 else im.resize((b[2] // 2, b[3] // 2), Image.BOX)
        sides[m] = side(m, im, b, q, f)
    return {
        **label(n, sides, s.settings),
        "size": size(q, a["scan"]),
        "places": n,
        "sides": sides,
        "cuts": cuts,
    }, None
