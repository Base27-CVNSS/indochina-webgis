"""Module 4, check, across sheets: does the map go on into the sheets around it? Roads, rivers and contours that cross an edge
cross the next sheet's edge at the same place. A witness for the cell that reads no number and no catalogue. It cannot see a
wrong origin, or a shift under about 170 m. Rule and test: docs/research/neighbour-joins.md.

Asked only for sheets that `decide` stopped, against the sheets it placed."""

from __future__ import annotations
import numpy as np
from . import cut, ticks
from .grid import load_cells
from .shape import HIGH, WIDE
from .store import Sheet

N, NEAR = 2400, 8  # points along an edge, from corner to corner; points two edges may be shifted
DEEP, SLANTS = (6, 30), (-1, -0.5, 0, 0.5, 1)  # px inside the edge that are read; how a line may run out to it
PASS, LEAST = 0.5, 2  # least score, and least neighbours
CHOSEN, LEAD = (
    0.35,
    0.2,
)  # print against catalogue: least score of the print's cell, and its lead over the catalogue's
STEP = {"R": (WIDE, 0), "L": (-WIDE, 0), "T": (0, HIGH), "B": (0, -HIGH)}
FACING = {"R": "L", "L": "R", "T": "B", "B": "T"}
CELLS: dict = {}


def setup(settings: dict):
    cut.tools()
    CELLS.update({i: (c["x_left"], c["y_bottom"]) for i, c in load_cells().items()})


def smooth(x, w=81):
    """Slow change taken out."""
    return x - np.convolve(x, np.ones(w) / w, "same")


def crossing(picture, cuts: dict, q: dict, side: str):
    """What crosses the edge, at N points from corner to corner, or None. The ink just inside the map is carried out to the edge
    along each slant; at each point the slant with the most ink counts."""
    k = cuts.get(f"edge_{side}")
    if not k:
        return None
    S = ticks.Side(picture, k, side, q, {"west": 0, "east": 1, "north": 1, "south": 0})
    d, at = S.dark, np.linspace(*S.ends, N)
    a = np.round(at).astype(int) - k["box"][0 if side in "TB" else 1]
    col = np.round([S.rim(v) for v in at]).astype(int)[:, None] + np.arange(*DEEP)
    a = np.repeat(a[:, None], col.shape[1], 1)
    good = (a >= 0) & (a < d.shape[0]) & (col >= 0) & (col < d.shape[1])
    e = np.where(good, d[np.clip(a, 0, d.shape[0] - 1), np.clip(col, 0, d.shape[1] - 1)], 0)
    out = [np.mean([np.roll(e[:, n], int(round(-s * (n + DEEP[0])))) for n in range(e.shape[1])], 0) for s in SLANTS]
    w = np.exp(-0.5 * (np.arange(-12, 13) / 3) ** 2)
    out = np.convolve(smooth(np.max([smooth(o) for o in out], 0)), w / w.sum(), "same")
    out[:25] = out[-25:] = 0  # the frame's own lines
    return out / out.std() if out.std() > 1e-3 else None


def agree(x, y) -> float:
    """The best correlation of two edges, shifted by NEAR points at most."""
    return max(
        float(np.dot(x[max(0, l) : N + min(0, l)], y[max(0, -l) : N - max(0, l)]) / (N - abs(l)))
        for l in range(-NEAR, NEAR + 1)
    )


def fit(edge, i: str, cell: tuple, at: dict) -> tuple[float, int]:
    """(sum of agreement with the placed sheets around this cell, over the root of their number; their number)"""
    r = []
    for side, (dx, dy) in STEP.items():
        for j in at.get((cell[0] + dx, cell[1] + dy), [])[:1]:
            x, y = edge(i, side), edge(j, FACING[side])
            if j != i and x is not None and y is not None:
                r.append(agree(x, y))
    return (sum(r) / len(r) ** 0.5, len(r)) if r else (0.0, 0)


def ask(edge, i: str, cell: tuple, at: dict) -> dict:
    """Do the sheets around a claimed cell back it, and better than any cell nearby?"""
    score, n = fit(edge, i, cell, at)
    near = [(cell[0] + WIDE * a, cell[1] + HIGH * b) for a in (-2, -1, 0, 1, 2) for b in (-1, 0, 1) if a or b]
    best = score > max(fit(edge, i, c, at)[0] for c in near)
    ok = score >= PASS and n >= LEAST and best
    return {"cell": list(cell), "score": round(score, 2), "neighbours": n, "best": best, "backed": ok}


def standard(f: list) -> bool:
    """A frame of one cell: a long sheet's edge is not where its neighbour's is."""
    return abs(f[1] - f[0] - WIDE) < 0.1 and abs(f[3] - f[2] - HIGH) < 0.1


def judge(edge, claims: dict, at: dict) -> dict:
    """claims: {stopped sheet: {"catalogue": cell, "print": cell if it names another}}. A sheet that is backed counts as a
    neighbour for the others, until no more are added."""
    at, done = {c: list(v) for c, v in at.items()}, set()
    while True:
        out = {}
        for i, c in claims.items():
            a = out[i] = {k: ask(edge, i, v, at) for k, v in c.items()}
            for k, p in a.items():  # two claims or more: the neighbours choose
                rest = [v["score"] for n, v in a.items() if n != k]
                p["chosen"] = bool(rest) and p["best"] and p["score"] >= CHOSEN and p["score"] - max(rest) >= LEAD
        new = {i: tuple(v["cell"]) for i, a in out.items() if i not in done for v in a.values() if v["backed"]}
        if not new:
            return out
        for i, cell in new.items():
            at.setdefault(cell, []).append(i)
            done.add(i)


def one(s: Sheet):
    """{stopped sheet: {"catalogue": ..., "print": ...}}"""
    at, stopped, seen = {}, [], {}
    for i in s.ids:
        r = s.get("decide", i)
        if r["declined"]:
            stopped.append(i)
        elif standard(f := r["answer"]["frame_km"]):
            at.setdefault((f[0], f[2]), []).append(i)

    def edge(i, side):
        if (i, side) not in seen:
            q = {c: v["px"] for c, v in s.get("corners", i)["answer"].items()}
            seen[i, side] = crossing(lambda c: cut.picture(i, c), s.get("cut", i)["answer"]["cuts"], q, side)
        return seen[i, side]

    claims = {}
    for i in stopped:
        claims[i] = {"catalogue": CELLS[i]}
        said = s.get("check", i)["answer"]["printed_cell"]
        if said and max(abs(a - b) for a, b in zip(said, CELLS[i])) >= 1:
            claims[i]["print"] = tuple(said)
    return judge(edge, claims, at), None
