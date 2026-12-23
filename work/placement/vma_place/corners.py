"""Module 2: where is the frame? Four corners in scan pixels, or which corners the finder declined.

Two finders, chosen by the setting "finder" (so by edge type):
  lines    the two frame lines, by darkness and by the colour they bound (below)
  network  one small network (net_corners.py)
A declined corner keeps its rough guess as "px" and says so in "why".

The line finder. A darkness profile runs across the window, from a strip beside the corner; its peaks are candidate
lines. The frame
line borders the map's colour, while the margin is plain paper: the line with the most colour just inside it and the
least just
outside it wins, or the nearest one when none stands out. It is started nine times around the rough guess, and
answers only when six
starts agree (docs/research/fresh-run.md, version 2)."""

from __future__ import annotations
import math
import numpy as np
from . import cut, open_side
from .shape import CORNERS, sides
from .store import Sheet

SIZE = 600  # px of a window
NEAR, FAR = 30, 230  # px from the corner: the strip the profile is taken from
SEARCH, BAND = 60, 10  # px to look either side of the guess; px inside and outside a line where colour is measured
STRONG = 0.5  # a frame line is at least this share of the darkest line
COLOUR_MIN, COLOUR_GAP = 3.0, 3.0  # least colour step across a line, and least lead over the next line
INK, INK_L = 15.0, 60  # black ink counts as this much colour below this lightness: line work is content too
INWARD = {"NW": (1, 1), "NE": (-1, 1), "SE": (-1, -1), "SW": (1, -1)}
STARTS = [(dx, dy) for dx in (-20, 0, 20) for dy in (-20, 0, 20)]
AGREE, WITHIN = 6, 4.0  # starts that must agree, and how closely (px)


def setup(settings: dict):
    cut.tools()


def lab(rgb) -> tuple:
    """sRGB (0 to 1) to CIE Lab, D65."""
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return 116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])


def frame_line(dark, colour, along: float, across: float, inward_along: int, inward: int) -> float | None:
    """Row of the frame line in a window whose rows run across it. along, across: the guess; None when there is no
    line."""
    a, b = sorted((int(along + inward_along * NEAR), int(along + inward_along * FAR)))
    a, b = max(a, 0), min(b, SIZE)
    profile, tint = dark[:, a:b].mean(1), colour[:, a:b].mean(1)
    base = np.median(profile)
    rows = range(max(3, int(across) - SEARCH), min(SIZE - 3, int(across) + SEARCH))
    peaks = [
        i for i in rows if profile[i] >= profile[i - 1] and profile[i] >= profile[i + 1] and profile[i] - base > 8
    ]
    if not peaks:
        return None
    top = max(profile[i] - base for i in peaks)
    peaks = [i for i in peaks if profile[i] - base >= STRONG * top]

    def step(i):
        before, after = tint[i - 5 - BAND : i - 5], tint[i + 5 : i + 5 + BAND]
        inside, outside = (after, before) if inward > 0 else (before, after)
        return (inside.mean() if len(inside) else 0) - (outside.mean() if len(outside) else 0)

    steps = {i: step(i) for i in peaks}
    best = max(steps, key=steps.get)
    second = max([v for i, v in steps.items() if i != best], default=-1e9)
    clear = steps[best] >= COLOUR_MIN and steps[best] - second >= COLOUR_GAP
    pick = best if clear else min(peaks, key=lambda i: abs(i - across))
    w = np.arange(pick - 3, pick + 4)
    v = np.clip(profile[w] - base, 0, None)
    return float((w * v).sum() / v.sum()) if v.sum() > 0 else float(pick)


def from_one_start(window: tuple, x: float, y: float, corner: str) -> tuple | None:
    """The corner in the window, from one guess."""
    L, A, B = window
    sx, sy = INWARD[corner]
    ox = slice(0, max(1, int(x) - 40)) if sx > 0 else slice(min(SIZE - 1, int(x) + 40), SIZE)
    oy = slice(0, max(1, int(y) - 40)) if sy > 0 else slice(min(SIZE - 1, int(y) + 40), SIZE)
    paper = np.median(A[oy, ox]), np.median(B[oy, ox])  # the paper's colour, from the quarter outside the map
    colour = np.hypot(A - paper[0], B - paper[1]) + INK * (L < INK_L)
    dark = 100 - L
    row = frame_line(dark, colour, x, y, sx, sy)
    column = frame_line(dark.T, colour.T, y, x, sy, sx)
    return None if row is None or column is None else (column, row)


def by_lines(im, x0: int, y0: int, guess: list, corner: str) -> tuple[list, str]:
    """The corner on the scan, and how many starts agreed; or the guess, and why not. x0, y0: the window's place on
    the scan."""
    window = lab(np.asarray(im.convert("RGB")) / 255.0)
    found = []
    for dx, dy in STARTS:
        p = from_one_start(window, guess[0] + dx - x0, guess[1] + dy - y0, corner)
        if p:
            found.append([float(x0 + p[0]), float(y0 + p[1])])
    if len(found) < AGREE:
        return guess, f"none: only {len(found)} starts found a line"
    middle = np.median(np.array(found), axis=0)
    near = [p for p in found if math.dist(p, middle) <= WITHIN]
    if len(near) < AGREE:
        return guess, f"none: unstable ({len(near)} of {len(found)} agree)"
    return [float(v) for v in np.mean(near, axis=0)], f"vote {len(near)}/9"


def outermost(s: Sheet, found: dict) -> dict:
    """On an open side, off the degree line and out to the map's edge."""
    q, out = {c: v["px"] for c, v in found.items()}, dict(found)
    _, _, left, right, *_ = sides(q)
    for c in open_side.corners(s.get("type")["answer"]["open"]):
        if found[c]["why"].startswith("none"):
            continue
        w, o = s.get("cut")["answer"]["cuts"][f"window_{c}"], q[open_side.ACROSS[c]]
        lean, at = (o[0] - q[c][0]) / (o[1] - q[c][1]), (q[c][0] - w["box"][0], q[c][1] - w["box"][1])
        d = open_side.outer(cut.picture(s.id, w), c, *at, lean, open_side.size(left, right))
        if d:
            d = -d if "W" in c else d
            level = q[{"NW": "NE", "NE": "NW", "SW": "SE", "SE": "SW"}[c]]
            rise = (level[1] - q[c][1]) / (level[0] - q[c][0]) * d
            out[c] = {
                "px": [round(q[c][0] + d, 2), round(q[c][1] + rise, 2)],
                "why": "outer line: the inner one is a degree line",
            }
    return out


def one(s: Sheet):
    if s.settings["finder"] == "network":
        r = s.get("net_corners")
        return outermost(s, r["answer"]), r["declined"]
    if s.settings["finder"] != "lines":
        raise ValueError(f"no corner finder called {s.settings['finder']}")
    k = s.get("cut")["answer"]
    out = {}
    for c in CORNERS:
        w = k["cuts"][f"window_{c}"]
        px, why = by_lines(cut.picture(s.id, w), *w["box"][:2], k["rough"][c], c)
        out[c] = {"px": [round(float(v), 2) for v in px], "why": why}
    no = [f"{c} {o['why']}" for c, o in out.items() if o["why"].startswith("none")]
    return out, "; ".join(no) or None
