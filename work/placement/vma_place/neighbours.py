"""Module 4, check, across sheets: does the cell that a sheet's neighbours name match the catalogue? True: it does
not (S7).
Needs every sheet's `check`; a sheet that is not named in the answer has too few neighbours to say."""

from __future__ import annotations
from .diagram_key import mismatch
from .grid import load_cells
from .store import Sheet

CELLS: dict = {}


def setup(settings: dict):
    CELLS.update({i: (c["x_left"], c["y_bottom"]) for i, c in load_cells().items()})


def one(s: Sheet):
    keys = {i: k for i in s.ids if (k := s.get("check", i)["answer"]["key"])}
    return mismatch(keys, CELLS), None
