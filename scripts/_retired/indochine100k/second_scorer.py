"""A second scorer for the print-alone blind test (plan: docs/research/review-r9-analyses.md, 6). Standard numpy and pyproj only; shares no
function with blind_561.py / blind_print.py. Own thin-plate spline in degrees, ellipsoidal distance.
  python3 scripts/indochine100k/second_scorer.py"""
import json, statistics, subprocess, sys
from pathlib import Path
import numpy as np
from pyproj import Geod
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"; G = Geod(ellps="WGS84")

def spline(features):
    p = np.array([f["properties"]["resourceCoords"] for f in features], float); g = np.array([f["geometry"]["coordinates"][:2] for f in features], float)
    c, s = p.mean(0), np.ptp(p, 0).max(); p = (p - c) / s; n = len(p)
    def basis(q):
        d2 = ((q[:, None] - p[None]) ** 2).sum(-1); return np.hstack([np.where(d2 > 0, d2 * np.log(np.maximum(d2, 1e-300)), 0), np.ones((len(q), 1)), q])
    M = np.zeros((n + 3, n + 3)); M[:n] = basis(p); M[n:, :n] = M[:n, n:].T
    w = np.linalg.solve(M, np.vstack([g, np.zeros((3, 2))])); return lambda q: basis((np.asarray(q, float) - c) / s) @ w

def main(ann):
    P = json.loads((W / "blind-print/points.json").read_text())["sheets"]; out = {}
    for sid, v in P.items():
        if len(v["pairs"]) < 2: continue
        f = spline(ann[sid]["items"][0]["body"]["features"])
        d = [G.inv(*f([p["pixel"]])[0], p["modern"][1], p["modern"][0])[2] for p in v["pairs"]]; out[sid] = statistics.median(d)
    return out

if __name__ == "__main__":
    sys.path[:0] = [str(Path(__file__).parent), str(W.parents[1] / "work/placement")]
    import accuracy_all as A                                          # only for the public annotations and the first scorer's values
    ann = {s: a for ed in ("1st", "2nd") for s, a in A.L[ed]["ann"].items()}; mine = main(ann)
    theirs = {s: float(np.median([np.hypot(*x) for k, x in ps])) for (e, s), ps in A.points(("blind-print",)).items() if len(ps) >= 2}
    diff = [abs(mine[s] - theirs[s]) for s in mine if s in theirs]
    print(json.dumps(dict(sheets=len(mine), median_m=round(statistics.median(mine.values()), 1), over_600=sum(x > 600 for x in mine.values()), compared=len(diff),
          largest_difference_m=round(max(diff), 1), published_median=json.loads((W / "blind-print/score.json").read_text())["all"]["median_m"], without_public=[s for s in mine if s not in theirs])))
