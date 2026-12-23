"""Witnesses: each tests one claim and says True (agrees), False (objects) or None (cannot tell). A claim is a frame in km from the
survey's axes, (west, east, south, north). Design: docs/research/general-structure.md.

Silence is never a yes. A witness says what it READS: those that read the same thing count as one source (judge.py).
To add one: a function here, a line in WITNESSES, and its name in the edition's file."""

from __future__ import annotations
import math
from typing import NamedTuple
from . import own_print
from .shape import HIGH, ORIGIN, WIDE, height_over_width, sides, uneven


def cell_in(f: list, cell) -> bool:
    """The frame is this cell, or holds it: a longer sheet goes on past its cell."""
    return f[0] <= cell[0] + 1 and f[1] >= cell[0] + WIDE - 1 and f[2] <= cell[1] + 1 and f[3] >= cell[1] + HIGH - 1


# --- where the sheet lies ---
def catalogue(f, e):
    """Backs its own cell. Against another it only cancels the title, which cannot tell one half from the other (PARTY)."""
    c = e["catalogue"]
    return own_print.agrees(f, c) if c else None


def title(f, e):
    """A place of the title's name lies on the sheet. It cannot tell a sheet's west half from its east half."""
    k, pad = WIDE + e["cfg"]["title_km"], e["cfg"]["title_km"]
    on = lambda x, y: f[0] - k <= x <= f[1] + k and f[2] - pad <= y <= f[3] + pad
    if not e["half"]:
        on = lambda x, y: f[0] - pad <= x <= f[1] + pad and f[2] - pad <= y <= f[3] + pad
    return True if any(on(x, y) for x, y in e["title"] or []) else None


def grades(f, e):
    c = e["printed_cell"]
    return cell_in(f, (c[0] - ORIGIN[0], c[1] - ORIGIN[1])) if c else None


def ticks(f, e):
    return {"pass": True, "outside": False}.get(e["ticks_at"](f))


def km(f, e):
    """Do the numbers at the corners name this frame? One of four or more may be a digit off."""
    n = e["numbers"]
    if len(n) < 2:
        return None
    for order in ("axes", "turned", "grid"):
        off = [v for v in n if abs(own_print.want(v, f, order) - v[2]) > 1]
        if not off or len(off) == 1 and len(n) >= 4 and own_print.slip(off[0], {"frame_km": f, "order": order}):
            return True
    return False


def neighbours(f, e):
    """The map goes on into the sheets around it."""
    return True if any(v["backed"] or v["chosen"] for v in e["edges"] if cell_in(f, v["cell"])) else None


def diagram(f, e):
    d, c = e["diagram_mismatch"], e["catalogue"]
    return None if d is None or not c or not own_print.agrees(f, c) else not d


# --- is it a frame, and are these its corners? ---
def shape(f, e):
    q, g = e["corners"], e["cfg"]
    if uneven(q, g["sides"], g["skew"]):
        return False
    return abs(height_over_width(q) / (e["shape"] * (f[3] - f[2]) / (f[1] - f[0])) - 1) <= g["shape"]


def km_box(f, e):
    b = {c: v for c, v in (e["km_box"] or {}).items() if v}
    return all(math.dist(v["px"], e["corners"][c]) <= e["cfg"]["box_px"] for c, v in b.items()) if b else None


def open_side(f, e):
    """The top and bottom lines end at the corner."""
    return None if e["runs_past"] is None else not e["runs_past"]


def ruler(f, e):
    """The printed km grid, where there is one: the size of the frame."""
    got = [abs(v - (f[2 * k + 1] - f[2 * k])) <= e["cfg"]["ruler_km"] for k, v in enumerate(e["ruler_km"]) if v]
    return all(got) if got else None


NEAR = 0.01  # a side or a scale fits a scan group: inside its own range, widened by this (scan_groups.py uses it too)


def scale(f, e):
    """The map's scale: metres per scan pixel across and down must agree and sit in a known scan group. Never says yes."""
    q, g = e["corners"], e["cfg"]; t, b, l, r, *_ = sides(q)
    across, down = 1000 * (f[1] - f[0]) / ((t + b) / 2), 1000 * (f[3] - f[2]) / ((l + r) / 2)
    if abs(across / down - 1) > g["scale_xy"]:
        return False
    m = (across + down) / 2
    if e.get("groups"):  # measured by the run (scan_groups.py): inside a group's own range, widened a little
        return None if any(x["lo"] * (1 - NEAR) <= m <= x["hi"] * (1 + NEAR) for x in e["groups"]) else False
    return None if any(abs(m / s - 1) <= g["scale_tol"] for s in g["scale_m_px"]) else False  # runs before 21 Dec, run d


def cell_lines(f, e):
    """No edge of this series lies just beside a cell line: it is on the line, or well past it. Never says yes
    (docs/research/print-checks-2026-12-21.md)."""
    if not (beside := e["cfg"].get("line_km")):  # [from, to] km from a line; absent in runs before 21 Dec, run g
        return None
    off = [abs(v - round(v / size) * size) for v, size in ((f[0], WIDE), (f[1], WIDE), (f[2], HIGH), (f[3], HIGH))]
    return False if any(beside[0] < d < beside[1] for d in off) else None


def whole_scan(f, e):
    w, h = e["scan_px"]
    return all(min(x, y, w - x, h - y) >= e["cfg"]["cut_px"] for x, y in e["corners"].values())


PARTY = {"catalogue"}  # has made a claim of its own, so its no is not an objection


class Witness(NamedTuple):
    ask: object
    reads: str  # witnesses that read the same thing are one source
    sees: str  # "cell": the wrong sheet or cell. "frame": wrong corners, wrong size


WITNESSES = {
    "catalogue": Witness(catalogue, "the sheet's name", "cell"),
    "title": Witness(title, "the sheet's name", "cell"),
    "grades": Witness(grades, "the margin", "cell"),
    "ticks": Witness(ticks, "the margin", "cell"),
    "km": Witness(km, "the margin", "cell"),
    "neighbours": Witness(neighbours, "the map at its edges", "cell"),
    "diagram": Witness(diagram, "the diagram", "cell"),
    "shape": Witness(shape, "the corners", "frame"),
    "km_box": Witness(km_box, "the corner boxes", "frame"),
    "open_side": Witness(open_side, "the frame's lines", "frame"),
    "ruler": Witness(ruler, "the printed grid", "frame"),
    "whole_scan": Witness(whole_scan, "the scan", "frame"),
    "scale": Witness(scale, "the corners", "frame"),
    "cell_lines": Witness(cell_lines, "the cell grid", "frame"),
}
