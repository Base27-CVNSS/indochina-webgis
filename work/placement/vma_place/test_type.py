#!/usr/bin/env python3
"""The three labels of a sheet, on drawn frames: no tiles, no network."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageDraw
from vma_place import sheet_type as T

CFG = {"double_from": 3, "odd_below": 6, "outer": 0.5, "broken": 0.05}
Q = {"NW": [500, 500], "NE": [4920, 500], "SW": [500, 6410], "SE": [4920, 6410]}
SCAN = [5420, 6910]


def sheet(band=True, right=True, left=True, spill=False, white=False):
    im = Image.new("RGB", SCAN, (235, 225, 200))
    d = ImageDraw.Draw(im)
    x1 = 4920 + 190 if right else 4920
    x0 = 310 if left else 500
    d.rectangle((500, 500, 4920, 6410), outline=0, width=4)
    for off, w, on in ((60, 3, band), (90, 3, band), (190, 12, True)):
        if not on:
            continue
        for y in (500 - off, 6410 + off):
            d.line((x0, y, x1, y), fill=0, width=w)
        if left:
            d.line((500 - off, 310, 500 - off, 6600), fill=0, width=w)
        if right:
            d.line((4920 + off, 310, 4920 + off, 6600), fill=0, width=w)
    if spill:
        d.rectangle((4900, 2000, 5419, 2900), fill=(120, 170, 190))
    if white:
        d.rectangle((5150, 0, 5419, 6909), fill=(255, 255, 255))
    win = {c: im.crop((x - 300, y - 300, x + 300, y + 300)) for c, (x, y) in Q.items()}
    sides = {}
    for k in T.SIDES:
        b = T.side_box(k, Q, SCAN)
        sides[k] = T.side(
            k, im.crop((b[0], b[1], b[0] + b[2], b[1] + b[3])).resize((b[2] // 2, b[3] // 2), Image.BOX), b, Q, 1.0
        )
    a = T.label(T.places(win, 1.0), sides, CFG)
    return a["type"], a["open"], a["broken"]


assert sheet() == ("double", [], []), sheet()
assert sheet(band=False) == ("single", [], []), sheet(band=False)
assert sheet(right=False) == ("double", ["right"], []), sheet(right=False)
assert sheet(spill=True) == ("double", [], ["right"]), sheet(spill=True)
assert sheet(right=False, white=True) == ("double", ["right"], []), (
    "the scanner's white beyond the paper is not a frame"
)
assert sheet(band=False, left=False, right=False)[0] == "odd"
s = lambda w, h, scan=(5000, 7000): T.size({"NW": [0, 0], "NE": [w, 0], "SW": [0, h], "SE": [w, h]}, list(scan))
assert (
    s(4430, 5910)["group"] == "usual"
    and s(8860, 5910)["group"] == "whole"
    and s(2632, 3510, (2950, 4200))["km"] == s(4430, 5910)["km"]
)
assert T.size({"NW": [0, 0], "NE": [4430, 0], "SW": [0, 5910], "SE": [3000, 5910]}, [5000, 7000])["group"] is None
print("test_type.py ok: single, double, open side, broken side, white beyond the paper, odd, sizes")
