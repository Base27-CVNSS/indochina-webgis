"""The test of vma_place/joins.py: each placed sheet in its own cell and in 60 wrong ones. Rule and result: docs/research/neighbour-joins.md.
Reads a finished run's corners and side strips; writes nothing.

    VMA_MAIN=... PYTHONPATH=work/placement python3 scripts/placement/joins.py build|test"""
import json, sys, random
from functools import lru_cache
from pathlib import Path
import numpy as np
from vma_place import cut, joins
from vma_place.paths import REPO

B = REPO / "work/placement/runs/modules-2026-12-20-a/results/2nd"; PASS, LEAST = joins.PASS, joins.LEAST
g = lambda m, i: json.loads((B / m / f"{i}.json").read_text())
cut.tools()


@lru_cache(None)
def crossing(i, side):
    q = {c: v["px"] for c, v in g("corners", i)["answer"].items()}; return joins.crossing(lambda c: cut.picture(i, c), g("cut", i)["answer"]["cuts"], q, side)


fit = lambda i, cell, at: joins.fit(crossing, i, cell, at)


def placed():
    """{cell: [sheets placed there]}, standard cells only"""
    at = {}
    for f in sorted((B / "decide").glob("*.json")):
        r = json.loads(f.read_text())
        if not r["declined"] and joins.standard(r["answer"]["frame_km"]): x = r["answer"]["frame_km"]; at.setdefault((x[0], x[2]), []).append(f.stem)
    return at


if __name__ == "__main__":
    at = placed(); own = {i: c for c, v in at.items() for i in v}; part = {"build": 0, "test": 1}[sys.argv[1]]
    ids = [i for i in sorted(own) if int(i[:8], 16) % 2 == part]; rnd = random.Random(7); R = []
    for i in ids:
        s, n = fit(i, own[i], at)
        if not n: continue
        others = rnd.sample([c for c in at if c != own[i]], 60)          # the same sheet put in 60 wrong cells, with the neighbours there
        w = sorted((fit(i, c, at) for c in others), reverse=True); w = [v for v, k in w if k >= LEAST] or [0.0]; R.append((n, s, w))
    for n in (1, 2, 3, 4):
        S = [r for r in R if r[0] == n]; print(n, "neighbours:", len(S), "sheets; own cell", np.percentile([r[1] for r in S], (5, 25, 50, 75)).round(2) if S else "", "; best of its wrong cells", np.percentile([r[2][0] for r in S], (50, 95, 100)).round(2) if S else "")
    W = np.array([v for r in R for v in r[2]]); print("wrong cells tried", len(W), "highest", np.sort(W)[-5:].round(2))
    for cut_ in (.4, .45, PASS, .55, .6): print(cut_, "right cell passes", sum(r[1] >= cut_ and r[0] >= LEAST for r in R), "of", len(R), "| wrong cells that pass", int((W >= cut_).sum()), "of", len(W))
