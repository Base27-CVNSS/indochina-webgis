"""python3 -m vma_place.test_final: a warped scan's corners land on the grid; an affine sheet does not move."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vma_place import final, judge
from vma_place.shape import SHIFT
from vma_place.final import on_half_km, position, tied

F, SQUARE = [-37.5, 0.0, 300.0, 350.0], {"NW": [300, 600], "NE": [4720, 610], "SE": [4710, 6510], "SW": [290, 6500]}
m = lambda a, b: max(np.hypot((x["lonlat"][0] - y["lonlat"][0]) * 105000, (x["lonlat"][1] - y["lonlat"][1]) * 110574) for x, y in zip(a, b))
D = np.hypot(final.PUBLISHED_SHIFT[0] - SHIFT[0], final.PUBLISHED_SHIFT[1] - SHIFT[1])  # the published shift is not the run's working one
assert abs(m(tied(SQUARE, F), judge.gcps(SQUARE, F)) - D) < 1  # a parallelogram: the same as the affine fit
WARPED = {**SQUARE, "SE": [4710, 6530]}
E = tied({k: [v[0] + 7, v[1] - 9] for k, v in SQUARE.items()}, [0.0, 37.5, 300.0, 350.0])  # the neighbour to the east
g = tied(WARPED, F)
assert g[2]["lonlat"] == E[0]["lonlat"] and g[8]["lonlat"] == E[6]["lonlat"]  # they meet, warped or not
assert m(g, judge.gcps(WARPED, F)) > 30
assert on_half_km([384.89, 385.01, -290.0, 337.2]) == [385.0, 385.0, -290.0, 337.2]
assert position("no-such-sheet", WARPED, F)[2] == g
print("final: ok")
