"""Module 3, read: the km printed in the boxes at the four corners of a double sheet. No expected value. Rule:
docs/research/network-corners-double.md."""

from __future__ import annotations
import re
from . import cut, words
from .store import Sheet

OUT, UP, GAP = 150, 2, 40  # px outside the corner; how much larger it is read; white between the pieces
EDGES = {"west": ("NW", "SW"), "east": ("NE", "SE"), "south": ("SW", "SE"), "north": ("NW", "NE")}


def setup(settings: dict):
    cut.tools()
    words.reader()


def km(text: str) -> float | None:
    """400K, 512K5, 512,5 -> km. Three or four digits, then perhaps K, then perhaps a half."""
    t = re.sub(r"[\s.,:;'\u2019\u00b7\u00b0\"]", "", text)
    m = re.fullmatch(r"(\d{3,4})(?:[KkXx%](5)?)?", t)
    if m and int(m[1]) <= 1850:
        return int(m[1]) + (0.5 if m[2] else 0)
    m = re.fullmatch(r"(\d{3,4})5", t)
    return int(m[1]) + 0.5 if m and int(m[1]) <= 1850 else None  # the K was not read


def box(im, corner: str, x: float, y: float):
    """The square outside the corner, as printed, and turned so that the km of the upright line can be read."""
    import numpy as np
    from PIL import Image

    x, y = round(x), round(y)
    a, b = (
        (x - OUT, x - 3) if "W" in corner else (x + 4, x + OUT + 1),
        (y - OUT, y - 3) if "N" in corner else (y + 4, y + OUT + 1),
    )
    g = np.asarray(im.convert("L").crop((a[0], b[0], a[1], b[1])), float)
    paper, ink = (
        np.median(g) - 8,
        np.percentile(g, 1),
    )  # the paper turned white, or the text finder takes the square for text
    p = Image.fromarray((np.clip((g - ink) / max(paper - ink, 1), 0, 1) * 255).astype(np.uint8)).convert("RGB")
    p = p.resize((p.width * UP, p.height * UP), Image.LANCZOS)
    return p, p.transpose(Image.ROTATE_270 if "W" in corner else Image.ROTATE_90)


def look(pictures: dict) -> dict:
    """{corner: (picture, x, y)} -> {edge: [[corner, km, text]]}"""
    from PIL import Image

    n = (OUT - 3) * UP + GAP
    page = Image.new("RGB", (4 * n, 2 * n), "white")
    order = list(pictures)
    for i, c in enumerate(order):
        for j, p in enumerate(box(pictures[c][0], c, *pictures[c][1:])):
            page.paste(p, (i * n + GAP // 2, j * n + GAP // 2))
    r = words.page(page)
    out = {e: [] for e in EDGES}
    for t, b in zip(r["lines"], r["boxes"]):
        v = km(t)
        i, j = int((b[0] + b[2]) / 2 // n), int((b[1] + b[3]) / 2 // n)
        if v is None or i > 3 or j > 1 or b[3] - b[1] > b[2] - b[0]:
            continue  # taller than wide: the other text, on its side
        e = next(e for e, two in EDGES.items() if order[i] in two and (e in ("south", "north")) == (j == 0))
        out[e].append([order[i], v, t])
    return out


def edges(read: dict) -> dict:
    """{edge: km, or None when nothing, or two different values, were read}"""
    return {e: r[0][1] if len({v for _, v, _ in r}) == 1 else None for e, r in read.items()}


def one(s: Sheet):
    if not s.settings["on"]:
        return None, None
    k = s.get("cut")["answer"]
    q = s.get("corners")["answer"]
    r = look(
        {
            c: (
                cut.picture(s.id, w := k["cuts"][f"window_{c}"]),
                q[c]["px"][0] - w["box"][0],
                q[c]["px"][1] - w["box"][1],
            )
            for c in q
        }
    )
    return {**edges(r), "read": r}, None
