"""Module 3, read: the grade labels printed beside the frame, read with no expected value. Top strip: longitudes;
left strip: latitudes."""

from __future__ import annotations
import numpy as np
import torch
from . import cut, tick_reader
from .store import Sheet

TAU, GATE = 3.0, -1.0  # lead over the next label, and over the free reading (tick_reader.labels)
NET = None


def setup(settings: dict):
    global NET
    cut.tools()
    torch.set_num_threads(1)
    NET = tick_reader.load()


def look(im, axis: str, x: int, y: int) -> list[dict] | None:
    """[{value, x, y, margin}]: the value in grades, its place on the scan, and how clearly it beat the next value."""
    return tick_reader.labels(NET, np.array(im.convert("L")), axis, x, y, TAU, GATE)


def one(s: Sheet):
    k = s.get("strips")["answer"]["cuts"]
    out = {}
    for side, axis in (("top", "longitude"), ("left", "latitude")):
        c = k[f"print_{side}"]
        out[axis] = look(cut.picture(s.id, c), axis, *c["box"][:2])
    return out, None
