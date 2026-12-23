"""Module 3, read: all other text in the strips beside the frame. The printed km values are picked from it later.
Each strip is read in pieces 900 px long, 750 px apart, as in cell_from_print_both.ocr."""

from __future__ import annotations
from . import cut, words
from .store import Sheet


def setup(settings: dict):
    cut.tools()
    words.reader()


def look(im, axis: str, x0: int, y0: int) -> list[dict]:
    """[{x, y, texts}]: the place of each piece on the scan and its text."""
    import numpy as np

    wide = axis == "longitude"
    n = im.width if wide else im.height
    out = []
    for o in range(0, max(1, n - 150), 750):
        box = (o, 0, min(n, o + 900), im.height) if wide else (0, o, im.width, min(n, o + 900))
        q = im.crop(box)
        if np.asarray(q.convert("L")).min() == 255:
            continue  # blank paper
        out.append({"x": x0 + box[0], "y": y0 + box[1], "texts": words.page(q)})
    return out


def one(s: Sheet):
    k = s.get("strips")["answer"]["cuts"]
    return {
        axis: look(cut.picture(s.id, k[f"print_{side}"]), axis, *k[f"print_{side}"]["box"][:2])
        for side, axis in (("top", "longitude"), ("left", "latitude"))
    }, None
