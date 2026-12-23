"""Module 3, read: the small diagram of neighbouring sheets above the map. Its place comes from the margin text, so
it is cut here,
in full size, by the same rules as every other cut (whole or waiting; downloads only when allowed)."""

from __future__ import annotations
import re
from . import cut, words
from .diagram_shapes import boxes
from .store import Sheet


def setup(settings: dict):
    cut.tools()
    words.reader()


def place(text: dict, margin: list, scan_width: int) -> list:
    """The diagram stands right of the line that names the map series; without that line, in the last part of the
    margin."""
    k = margin[2] / text["width"]
    line = [b for t, b in zip(text["lines"], text["boxes"]) if re.search(r"IND[O0]", t, re.I)]
    a0, a1, b1 = (
        (line[0][2] - 60, text["width"], line[0][3] + 40) if line else (int(text["width"] * 0.85), text["width"], 260)
    )
    x0, x1 = int(margin[0] + a0 * k), min(scan_width, int(margin[0] + a1 * k))
    return [x0, 0, x1 - x0, int(b1 * k)]


def many(t: str | None) -> bool:
    return len(re.findall(r"\d{2,3}", t or "")) >= 2 or len(re.sub(r"\D", "", t or "")) >= 5


def look(im) -> list[dict]:
    """The boxes of the diagram with their text and their place relative to the sheet's own box. A box with several
    numbers is split."""
    import numpy as np

    a = np.asarray(im.convert("RGB"))
    out = []
    for b in boxes(a):
        x0, y0, x1, y1 = b["bbox"]
        c = a[y0 + 2 : y1 - 2, x0 + 2 : x1 - 2]
        b["text"] = words.small(c) if c.size else ""
        k, m = max(1, round(b["w_units"])), max(1, round(b["h_units"]))
        if not (max(b["w_units"], b["h_units"]) >= 1.7 and many(b["text"])):
            out.append(b)
            continue
        cw, ch = (x1 - x0) / k, (y1 - y0) / m
        for i in range(k):
            for j in range(m):
                q = [int(x0 + i * cw), int(y0 + j * ch), int(x0 + (i + 1) * cw), int(y0 + (j + 1) * ch)]
                out.append(
                    {
                        **b,
                        "bbox": q,
                        "dc": b["dc"] + i - (k - 1) / 2,
                        "dr": b["dr"] + j - (m - 1) / 2,
                        "w_units": b["w_units"] / k,
                        "h_units": b["h_units"] / m,
                        "text": words.small(a[q[1] + 3 : q[3] - 3, q[0] + 3 : q[2] - 3]),
                        "split_from": b["text"],
                    }
                )
    return [
        {k: v.item() if hasattr(v, "item") else [int(x) for x in v] if k == "bbox" else v for k, v in b.items()}
        for b in out
    ]


def one(s: Sheet):
    k = s.get("cut")["answer"]
    text = s.get("margin")["answer"]
    box = place(text, k["cuts"]["margin"]["box"], k["scan"][0])
    c = cut.cut(s.id, {"diagram": (box, box[2])})["diagram"]
    return {"cut": c, "boxes": look(cut.picture(s.id, c))}, None
