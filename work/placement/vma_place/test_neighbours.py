"""The open side's two lines, the limits of a frame, and the map going on into the next sheet, on made-up pictures."""

import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vma_place import joins, open_side
from vma_place.box_numbers import km
from vma_place.shape import uneven


def corner(inner_goes_on: bool):
    """A north-east corner: the edge at x 320, another line at 300, the top line at y 200."""
    im = Image.new("L", (600, 600), 240)
    d = ImageDraw.Draw(im)
    d.line([0, 200, 320, 200], fill=20, width=3)
    d.line([320, 200, 320, 599], fill=20, width=3)
    d.line([300, 120 if inner_goes_on else 200, 300, 599], fill=20, width=3)
    return im


assert abs(open_side.outer(corner(True), "NE", 300, 200, 0, 1) - 20) <= 1  # the inner line is a degree line
assert open_side.outer(corner(False), "NE", 300, 200, 0, 1) is None  # an empty border: the corner stands
assert open_side.goes_on(corner(False), "NE", 300, 200) <= open_side.ENDS

q = {"NW": (0, 0), "NE": (4400, 0), "SE": (4400, 5900), "SW": (0, 5900)}
lean = {**q, "NW": (40, 0), "NE": (4440, 0)}  # leaning, with sides still equal
assert not uneven(q, 0.0045, 0.01) and uneven(lean, 0.0045, 0.0045) and not uneven(lean, 0.0045, 0.01)
for c in q:
    assert uneven({**q, c: (q[c][0] + 42, q[c][1] + 42)}, 0.0045, 0.01)  # one wrong corner

assert km("600kms") == 600 and km("475km") == 475 and km("654500") == 654.5 and km("000K") is None and km("0K") == 0

r = np.random.default_rng(1)
lines = {}


def edge(i, side):
    return lines[i, side]


def new(i, **same):
    for s in "LRTB":
        x = joins.smooth(np.convolve(r.normal(size=joins.N), np.ones(7) / 7, "same"))
        lines[i, s] = same.get(s, x / x.std())


new("a")
new("b", L=np.roll(lines["a", "R"], 4))  # east of a, a little shifted
new("c", T=lines["a", "B"])  # south of a
new("far")
at = {(37.5, 0.0): ["b"], (0.0, -50.0): ["c"], (300.0, 0.0): ["far"], (337.5, 50.0): ["far"]}
assert joins.ask(edge, "a", (0.0, 0.0), at)["backed"]
assert not joins.ask(edge, "a", (300.0, 50.0), at)["backed"]  # a wrong cell
assert not joins.ask(edge, "a", (0.0, 0.0), {(37.5, 0.0): ["b"]})["backed"]  # one neighbour is not enough
claims = {"x": {"catalogue": (300.0, 50.0), "print": (0.0, 50.0)}}
new("x", B=lines["a", "T"])
out = joins.judge(edge, claims, {(0.0, 0.0): ["a"], (37.5, 0.0): ["b"], (300.0, 0.0): ["far"]})
assert out["x"]["print"]["chosen"] and not out["x"]["print"]["backed"]  # one neighbour, but it settles two claims
assert joins.standard([0, 37.5, 0, 50]) and not joins.standard([0, 37.5, 0, 54.5])
print("test_neighbours.py ok: two lines, leaning frame, numbers, next sheet")
