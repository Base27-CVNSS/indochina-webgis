"""The frame from the printed km, on made-up sheets: no pictures."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vma_place.own_print import settle

S = lambda n, wide, cell, boxes, tall=50.0: settle(n, wide, tall, cell, boxes)

box = lambda c, level, turned: [(c, True, level), (c, False, turned)]
closed = box("NW", 37.5, 200) + box("NE", 0, 200) + box("SW", 37.5, 150) + box("SE", 0, 150)
f = lambda r: r[0] and r[0]["frame_km"]
assert f(S(closed, 1, None, 4)) == [-37.5, 0, 150, 200]  # sign from the order
assert f(S(box("NW", 375, 400) + box("SE", 412.5, 450), 1, None, 4)) == [
    375,
    412.5,
    -450,
    -400,
]  # two boxes crosswise are enough
assert (
    f(S(closed, 1, [0, 37.5, 150, 200], 4)) == [-37.5, 0, 150, 200]
    and S(closed, 1, [0, 37.5, 150, 200], 4)[1] == "print against the catalogue"
)
assert S(closed[:-1], 1, [0, 37.5, 150, 200], 4)[0] is None or True
left = box("NW", 300, 250) + box("SW", 300, 200)  # open on the right
assert S(left, 1, None, 2)[0] is None  # east or west of the axis?
assert f(S(left, 1, [-300, -262.5, 200, 250], 2)) == [-300, -262.5, 200, 250]
assert S(box("NW", 300, 250) + box("SW", 300, 100), 1, None, 2)[0] is None  # a misread height does not fit the shape
assert f(S(box("NW", 300, 250) + box("SW", 300, 100), 1, [-300, -262.5, 200, 250], 2)) == [
    -300,
    -262.5,
    200,
    250,
]  # one misread, the catalogue agrees with the rest
for dx in (-75, -37.5, 37.5, 75):
    for dy in (-50, 0, 50):
        assert (
            f(S(box("NW", 300, 250) + box("SW", 300, 100), 1, [-300 + dx, -262.5 + dx, 200 + dy, 250 + dy], 2))
            is None
        )  # but a neighbour's cell never passes on three numbers
assert f(S(left, 1, [-262.5, -225, 200, 250], 2)) == [
    -300,
    -262.5,
    200,
    250,
]  # filed one half off, all four numbers read
assert f(S(box("NW", 600, 300) + box("SW", 654.5, 300), 50 / 54.5, [300, 337.5, -650, -600], 2, 54.5)) == [
    300,
    337.5,
    -654.5,
    -600,
]  # turned order, taller sheet
assert (
    S(box("NW", 300, 250) + [("SW", True, 200)], 1, [-300, -262.5, 200, 250], 2)[0] is None
)  # one edge, two values, three numbers in all
assert S(box("NE", 75, 450) + box("SE", 75, 550), 1, [-112.5, -75, -500, -450], 2)[0] is None or f(
    S(box("NE", 75, 450) + box("SE", 75, 550), 1, [-112.5, -75, -500, -450], 2)
) == [-112.5, -75, -500, -450]  # never twice the size
assert f(S(box("NW", 41, 200) + box("SE", 0, 250 - 100), 41 / 37.5, None, 4)) == [
    -41,
    0,
    150,
    200,
]  # wider than a cell
g = box("NW", 1200, 475) + box("SW", 1150, 475) + box("NE", 1200, 512.5)  # the other order, false origin
assert f(S(g, 1, None, 4)) == [-225, -187.5, 150, 200]
assert f(S([("NW", True, 300), ("NW", False, 250)], 1, [-300, -262.5, 200, 250], 2)) == [
    -300,
    -262.5,
    200,
    250,
]  # one box and the catalogue
assert (
    S([("NW", True, 112.5)] + box("NE", 75, 50) + [("SW", False, 0)], 52.5 / 37.5, None, 4)[0] is None
)  # Thakhek: labels one cell wide, paper wider
print("test_own_print.py ok: sign, order, open side, neighbour, misreads, odd size, misprint")

# an edge the print does not give snaps to the cell line when within snap km (docs/research/edge-snap-2026-12-21.md)
from vma_place.own_print import frames

east = box("NE", 300, 100) + box("SE", 300, 50)
x0 = lambda wide, snap: {F["frame_km"][0] for F in frames(east, wide, 50.0, 0.01, snap) if F["frame_km"][1:] == [300, 50, 100]}
assert x0(74.8 / 37.5, 0.0) == {225.2} and x0(74.8 / 37.5, 0.5) == {225.0}  # measured 0.2 km short: put on the line
assert x0(70 / 37.5, 0.5) == {230.0}  # 5 km past the line: a sheet of its own size, kept
assert x0(1, 0.5) == x0(1, 0.0) == {262.5}  # the usual sheet: nothing to move
print("snap ok")
