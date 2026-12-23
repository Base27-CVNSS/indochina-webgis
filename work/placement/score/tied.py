"""The tied positions (vma_place/final.py) against the affine ones: joins, and the ground error on the same blind clicks. Rule and marks: docs/research/joins-2026-12-21.md.
  export VMA_MAIN=~/Work/Projects/vma-fresh-run/main PYTHONPATH=work/placement:work/placement/score:scripts/indochine100k:scripts/placement:docs/paper-placement/journal
  python3 work/placement/score/tied.py score affine|corrected|tied OUT     ground_points.py on these positions; writes OUT/ground-points.{json,tsv} (corrected: the two corners and the edges, affine)
  python3 work/placement/score/tied.py joins                    gaps between neighbours' corners, before and after"""
import contextlib, io, json, sys
from collections import Counter
from pathlib import Path
import numpy as np
from vma_place import final, judge
REPO = Path(__file__).resolve().parents[3]; J = REPO / "docs/paper-placement/journal"; ARGS = sys.argv[1:]; sys.argv = ["x", "none"]

def positions(N, how):
    out = {}
    for i, (q0, f0, g0) in N.RAN.items():      # the run's own corners, frame and points
        q, f, g = final.position(i, q0, f0, N.how.get(i) == "degree lines"); out[i] = {"affine": g0, "corrected": judge.gcps(q, f), "tied": g}[how]
    return out

def score(how, out):
    import blind_cleared as C
    N = C.P_
    N.points.update(positions(N, how))
    out = Path(out); out.mkdir(parents=True, exist_ok=True); src = (J / "ground_points.py").read_text(); a = "H = Path(__file__).parent;"; assert src.count(a) == 1
    exec(compile(src.replace(a, f"H = Path({str(out)!r});"), "ground_points.py", "exec"), {"__name__": "scored", "__file__": str(J / "ground_points.py")})

def joins():
    with contextlib.redirect_stdout(io.StringIO()): import results_numbers as N
    old, new, at = positions(N, "affine"), positions(N, "tied"), {"NW": 0, "NE": 2, "SW": 6, "SE": 8}; m = lambda a, b: float(np.hypot((a[0] - b[0]) * 111320 * np.cos(np.radians(a[1])), (a[1] - b[1]) * 110574)); I = sorted(new); rows = []
    for n, a in enumerate(I):
        for b in I[n + 1:]:
            if N.ed[a] != N.ed[b]: continue
            for ca, x in at.items():
                for cb, y in at.items():
                    if ca != cb and m(old[a][x]["lonlat"], old[b][y]["lonlat"]) < 1500: rows.append((m(new[a][x]["lonlat"], new[b][y]["lonlat"]), m(old[a][x]["lonlat"], old[b][y]["lonlat"]), N.name[a], ca, N.name[b], cb, N.ed[a]))
    for k, t in ((1, "before"), (0, "after")): v = np.array([r[k] for r in rows]); print(t, len(v), "pairs, median", round(float(np.median(v)), 2), "| over 5, 25, 50, 100 m:", [int((v > x).sum()) for x in (5, 25, 50, 100)])
    [print("  ", round(r[0], 1), "was", round(r[1], 1), *r[2:]) for r in sorted(rows, reverse=True)[:6]]
    mv = {i: max(m(p["lonlat"], q["lonlat"]) for p, q in zip(old[i], new[i])) for i in I}; v = np.array(list(mv.values())); print("largest move of a sheet: median", round(float(np.median(v)), 1), "p90", round(float(np.percentile(v, 90)), 1))
    [print("  ", round(mv[i]), N.name[i], N.ed[i], N.edge[i], N.how.get(i, "auto")) for i in sorted(mv, key=mv.get)[::-1][:16]]

if __name__ == "__main__": score(*ARGS[1:]) if ARGS[0] == "score" else joins()
