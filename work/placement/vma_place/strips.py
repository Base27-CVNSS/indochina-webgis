"""Module 1, round 2: the strips that need the found corners. Top and left margins beside the frame, for the printed
cell.
Same boxes as cell_from_print_561.strips. A declined corner stands at its rough guess, as in the 428 run."""

from __future__ import annotations
from . import cut
from .store import Sheet


def setup(settings: dict):
    cut.tools()


def one(s: Sheet):
    c = {k: v["px"] for k, v in s.get("corners")["answer"].items()}
    out, inn, over = (s.settings[k] for k in ("out_px", "in_px", "over_px"))
    edges = {
        "top": (
            c["NW"][0] - over,
            min(c["NW"][1], c["NE"][1]) - out,
            c["NE"][0] + over,
            max(c["NW"][1], c["NE"][1]) + inn,
        ),
        "left": (
            min(c["NW"][0], c["SW"][0]) - out,
            c["NW"][1] - over,
            max(c["NW"][0], c["SW"][0]) + inn,
            c["SW"][1] + over,
        ),
    }
    B = {}
    for k, (x0, y0, x1, y1) in edges.items():
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), int(x1), int(y1)
        B[f"print_{k}"] = ([x0, y0, x1 - x0, y1 - y0], x1 - x0)
    return {"cuts": cut.cut(s.id, B)}, None
