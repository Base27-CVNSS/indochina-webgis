"""Self-check of four steps on made-up sheets whose answer is known: line finder, cell vote, placement, decision. No scans.
python3 work/placement/vma_place/test_steps.py"""

import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image
from pyproj import Geod, Transformer
from vma_place import corners, decide, grid, judge, place, print_cell, record
from vma_place.shape import CORNERS, GRADE, PARIS

# A cell of 37.5 x 50 km, 100 px to the km, its lower left corner at (25 + 37.5 * 10, 50 * 12) km.
X, Y, PX = 400.0, 600.0, 100
Q = {"NW": [1000, 1000], "NE": [4750, 1000], "SE": [4750, 6000], "SW": [1000, 6000]}
at = lambda x, y: (1000 + (x - X) * PX, 6000 - (y - Y) * PX)
CELL = {"x_left": X, "y_bottom": Y, "centre_off_km": [0, 0], "name": "made up"}


def line_finder():
    """A drawn corner: white paper, a black line, a tinted map inside. The line nearer the guess is a decoy."""
    im = np.full((600, 600, 3), 250, np.uint8)
    im[300:, 320:] = (200, 225, 190)
    im[298:302, 320:] = im[300:, 318:322] = 0
    im[270:273, 320:] = 0  # a thin second line in the margin
    px, why = corners.by_lines(Image.fromarray(im), 5000, 7000, [5310, 7290], "NW")
    assert math.dist(px, (5319.5, 7299.5)) < 1.5 and why.startswith("vote"), (px, why)
    blank = Image.new("RGB", (600, 600), "white")
    px, why = corners.by_lines(blank, 0, 0, [300, 300], "NW")
    assert px == [300, 300] and why.startswith("none")  # it declines and keeps the guess


def km(values, axis):
    """Text read beside the frame: km numbers where they belong."""
    out = []
    for v in values:
        x, y = at(v, Y + 50) if axis == "longitude" else at(X, v)
        out.append({"x": x, "y": y, "texts": {"lines": [str(v)], "boxes": [[0, 0, 0, 0]]}})
    return out


def cell_vote():
    both = {"longitude": km([410, 420, 430], "longitude"), "latitude": km([610, 620, 640], "latitude")}
    none = {"longitude": [], "latitude": []}
    assert print_cell.printed_cell(Q, none, both) == [X, Y]
    assert print_cell.printed_cell(Q, none, {"longitude": both["longitude"]}) is None  # one axis is not enough
    assert (
        print_cell.printed_cell(Q, {"longitude": None, "latitude": None}, {"longitude": None}) is None
    )  # blank strips
    back = Transformer.from_crs("+proj=longlat +ellps=clrk80ign", grid.TO_DEGREES.source_crs, always_xy=True)
    lon, lat = grid.TO_DEGREES.transform((X + 20) * 1000, (Y + 20) * 1000)
    g = {"longitude": [], "latitude": []}
    for k in (0, 1):
        a, b = round((lon - PARIS) / GRADE, 1) + k / 10, round(lat / GRADE, 1) + k / 10
        x, _ = back.transform(PARIS + a * GRADE, grid.TO_DEGREES.transform((X + 20) * 1000, (Y + 50) * 1000)[1])
        _, y = back.transform(grid.TO_DEGREES.transform(X * 1000, (Y + 20) * 1000)[0], b * GRADE)
        g["longitude"].append({"value": a, "x": at(x / 1000, Y)[0], "y": 900, "margin": 5})
        g["latitude"].append({"value": b, "x": 900, "y": at(X, y / 1000)[1], "margin": 5})
    top = print_cell.votes(Q, g, None)[0]
    assert top[0] == 4 and list(top[3:]) == [X, Y], top  # grades name the same cell as km


def placing():
    scale = [1e6 / PX / 1000] * 2
    p = place.place(CELL, Q, scale)
    assert p["rule"] == "standard cell" and p["frame_km"] == [X, X + 37.5, Y, Y + 50]
    assert len(p["gcps"]) == 9 and p["warp_gap_m"] < 5
    by = {tuple(g["pixel"]): g["lonlat"] for g in p["gcps"]}
    geod = Geod(ellps="clrk80ign")
    for c, x, y in (("NW", X, Y + 50), ("SE", X + 37.5, Y)):  # the survey's point, moved 514 m east and 27 m south
        bare = grid.TO_DEGREES.transform(x * 1000, y * 1000)
        a, _, d = geod.inv(*bare, *by[tuple(Q[c])])
        assert abs(d * math.sin(math.radians(a)) - 514) < 3 and abs(d * math.cos(math.radians(a)) + 27) < 3, (a, d)
    wide = {**Q, "NE": [8500, 1000], "SE": [8500, 6000]}
    for off, want in (([10, 0], [X, X + 75]), ([-10, 0], [X - 37.5, X + 37.5])):  # a whole sheet, east or west
        assert place.place({**CELL, "centre_off_km": off}, wide, scale, None, 2.0)["frame_km"][:2] == want


def deciding():
    cfg = dict(sides=0.0045, skew=0.01, shape=0.02, cut_px=40, ruler_km=0.2, tick_tries=2, tick_check=True, box_px=12)
    found = {c: {"px": Q[c], "why": "vote 9/9"} for c in CORNERS}
    p = {"frame_km": [X, X + 37.5, Y, Y + 50]}
    good = {"ruler_km": [37.5, 50], "diagram_mismatch": False, "scan_px": [6000, 7000], "whole_sheet": False}
    good |= {"tick_tries": {}, "tick_frame": "pass", "printed_cell": [X, Y], "ticks": [], "name_twice": False}
    say = lambda f=found, **e: decide.weigh(f, {**good, **e}, p, 1.0, CELL, cfg)
    assert say() == ([], [])
    assert say(diagram_mismatch=True) == (
        [],
        ["S7 catalogue mismatch"],
    )  # the print overrules it, and that is written down
    assert say(diagram_mismatch=True, printed_cell=None)[0] == ["S7 catalogue mismatch"]
    assert say(printed_cell=[X + 37.5, Y])[0] == ["S19 print contradicts catalogue cell"]
    assert say(printed_cell=None) == ([], [])  # the neighbour diagram backs it
    assert say(printed_cell=None, diagram_mismatch=None)[0] == ["S18 no support in print"]
    assert say(tick_frame="outside")[0] == [
        "S20 ticks vs frame: outside"
    ]  # the printed cell cannot overrule this one
    no = {**found, "NE": {"px": Q["NE"], "why": "none: unstable"}}
    assert say(no)[0] == ["S3 corner declined"]


def asking():
    """What a stopped sheet asks of a person: corners in doubt first, and only those."""
    ok = {c: {"why": "vote 9/9"} for c in CORNERS}
    no = {**ok, "NE": {"why": "none: unstable"}}
    say = lambda f, *signals: [(n["task"], n["at"]) for n in record.needs(list(signals), f)]
    assert say(no, "S3 corner declined", "S10 opposite sides", "S20 ticks vs frame: outside") == [
        ("corner", ["NE"]),
        ("ticks", []),
    ]
    assert say(ok, "S22 frame line runs past the corner: SW", "S21 corner vs km box: NW SE") == [
        ("corner", ["NW", "SE", "SW"])
    ]
    assert say(ok, "S10 opposite sides") == [("corners", list(CORNERS))]
    assert say(ok, "no method for this edge") == [("corners", list(CORNERS)), ("km", [])]
    assert say(ok, "S23 print and catalogue differ") == [("km", [])]
    did = {**ok, "NE": {"why": "clicked by a person"}}
    assert say(did, "S22 frame line runs past the corner: NE") == [("look", [])]  # not asked twice
    assert say(did, "S10 opposite sides") == [("corners", ["NW", "SE", "SW"])]

    # no answer and no reason is not a placement
    said = lambda *why: [(n["task"], n["at"]) for n in record.needs(list(why), {})]
    assert said("only the margin for the cell") == [("look", [])]
    assert said("the margin objects", "shape objects") == [("corners", list(CORNERS)), ("km", [])]
    assert record.stopped({"answer": None, "declined": None}) == ["no method for this edge"]
    assert record.stopped({"answer": {"gcps": []}, "declined": "S3 corner declined; S8 scan cut"}) == [
        "S3 corner declined",
        "S8 scan cut",
    ]
    assert record.stopped({"answer": {"gcps": []}, "declined": None}) == []


def two_readings():
    """225 read at one corner and 226 at the other (Plaine des Jarres (E)): both stay claims, and the cell lines choose."""
    n = [("NE", True, 225.0), ("NE", False, 300.0), ("SE", True, 226.0), ("SE", False, 250.0)]
    q = {c: [1000 + 4425 * ("E" in c), 1000 + 5900 * ("S" in c)] for c in CORNERS}
    g = {"witnesses": ["km", "cell_lines"], "shape": 0.01, "snap_km": 0.5, "line_km": [0.3, 2.5]}
    ask = lambda f: judge.WITNESSES["cell_lines"].ask(f, {"cfg": g})
    C = judge.claims(None, {"corners": q, "numbers": n, "shape": 1.0, "tall": 50.0}, g)
    west = {c["frame"][0]: ask(c["frame"]) for c in C if c["frame"][0] < 0}
    assert west == {-262.5: None, -263.5: False}, west
    assert ask([-262.5, -225, 251, 301]) is False
    assert ask([-15.0, 37.5, 50, 100]) is None  # a sheet drawn well past its cell
    assert ask([-300, -263.25, 250, 299]) is False


for check in (line_finder, cell_vote, placing, deciding, asking, two_readings):
    check()
print("test_steps.py ok: line finder, cell vote, placement, decision, work list, two readings")
