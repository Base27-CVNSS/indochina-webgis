"""After a run: do the meridians and parallels printed across the map lie where the placement puts them?
Rule and test: docs/research/print-checks-2026-12-21.md.

    python3 -m vma_place.line_check RUN [WORKERS]      writes RUN/line-check.json; needs only saved tiles

It moves nothing. A sheet it objects to goes to a person (score/table.py). Single-edge sheets print no such lines: not asked."""

from __future__ import annotations
import json, math, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from pyproj import Transformer
from . import cut
from .shape import CORNERS, GRADE, PARIS, ellipsoid, projection

SCAN, STEP = 2.1, 0.2  # scan pixels per pixel looked at; grades between two printed lines
REACH_M, LIMIT_M = 1400, 150  # how far to each side a line is looked for; how far off it may lie
EVERY, LONG, SIDE = 30, 28, 6  # px: a look every 30 along a line, over 56 of its length, against the paper 6 to each side
DARK, WIDE_PX = 18, 4  # how much darker than its sides; looks within 4 px of one offset are one line
SEEN, LEAD, LOOKS = 0.5, 0.2, 8  # share of the looks that see it; more than at any other offset; looks at least

FWD = Transformer.from_crs(ellipsoid(), projection(False), always_xy=True)
INV = Transformer.from_crs(projection(False), ellipsoid(), always_xy=True)


def km(lon, lat):
    """Grades to km from the survey's axes."""
    x, y = FWD.transform(np.asarray(lon, float) * GRADE + PARIS, np.asarray(lat, float) * GRADE)
    return np.stack([x, y], -1) / 1000


def grades(q):
    q = np.asarray(q, float)
    a, b = INV.transform(q[..., 0] * 1000, q[..., 1] * 1000)
    return np.stack([(np.asarray(a) - PARIS) / GRADE, np.asarray(b) / GRADE], -1)


def looks(g, A, box, kind: int, v: float, reach: int):
    """Along one line: at each look, how much darker each offset is than its two sides. -> (offsets, looks x offsets)"""
    x0, y0, x1, y1 = box
    C = grades(np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float) @ A[:, :2].T + A[:, 2])[:, 1 - kind]
    t = np.linspace(C.min(), C.max(), 1500)
    L = km(np.full_like(t, v), t) if kind == 0 else km(t, np.full_like(t, v))
    L = (L - A[:, 2]) @ np.linalg.inv(A[:, :2]).T
    L = L[(L[:, 0] > x0) & (L[:, 0] < x1) & (L[:, 1] > y0) & (L[:, 1] < y1)]
    off, al = np.arange(-reach - SIDE, reach + SIDE + 0.1), np.arange(-LONG, LONG + 0.1, 2)
    out = []
    if len(L) > 1:
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
        at = lambda s: np.array([np.interp(s, d, L[:, 0]), np.interp(s, d, L[:, 1])])
        for s in np.arange(EVERY, d[-1] - EVERY, EVERY):
            p, u = at(s), at(s + 25) - at(s)
            u = u / np.hypot(*u)
            n = np.array([1.0, 0.0]) if kind == 0 else np.array([0.0, 1.0])
            n = n - (n @ u) * u  # to the right for a meridian, down for a parallel
            n = n / np.hypot(*n)
            X, Y = (np.rint(p[j] + off[:, None] * n[j] + al * u[j]).astype(int) for j in (0, 1))
            ok = (X >= x0 + 5) & (X <= x1 - 5) & (Y >= y0 + 5) & (Y <= y1 - 5)  # not the frame's own lines
            z = np.where(ok, g[Y.clip(0, g.shape[0] - 1), X.clip(0, g.shape[1] - 1)], np.nan)
            whole = ok.mean(1) > 0.7
            q = np.full(len(off), np.nan)
            if whole.any():
                q[whole] = np.nanmedian(z[whole], 1)
            out.append(np.minimum(q[: -2 * SIDE], q[2 * SIDE :]) - q[SIDE:-SIDE])
    return off[SIDE:-SIDE], np.array(out)


def offset(off, D) -> dict | None:
    """Where the line is: the offset most looks agree on, if no other is nearly as good."""
    if len(D) < LOOKS:
        return None
    hit, open_ = np.nan_to_num(D, nan=-1) > DARK, ~np.isnan(D)
    if open_[:, len(off) // 2].mean() < 0.5:
        return None  # its place is on the frame's own line, where it cannot be told apart (Muong Phine (W))
    w = lambda H: np.array([H[:, max(0, j - WIDE_PX) : j + WIDE_PX + 1].any(1).sum() for j in range(len(off))])
    n = w(open_)
    share = np.where(n >= LOOKS, w(hit) / np.maximum(n, 1), 0)
    top = share.max()
    j = int(np.median(np.flatnonzero(share == top)))
    j = int(np.flatnonzero(share == top)[np.abs(np.flatnonzero(share == top) - j).argmin()])
    rest = share[np.abs(np.arange(len(off)) - j) > 2 * WIDE_PX + 1].max(initial=0)
    near = slice(max(0, j - WIDE_PX), j + WIDE_PX + 1)
    best = [off[near][int(np.nanargmax(d[near]))] for d, h in zip(D, hit) if h[near].any()]
    return {"seen": round(float(top), 2), "next": round(float(rest), 2), "px": float(np.median(best)) if best else 0.0}


def check(sid: str, corners: dict, frame: list, move=(0.0, 0.0)) -> dict:
    """{says, lines: {'lon 114.20': {seen, next, m}}}. corners: scan pixels. move: km added to the frame (for the test)."""
    cut.tools()
    w, h = cut.scan_size(sid)
    width = round(w / SCAN)
    if any(not q.exists() for _, q in cut.tile_files(sid, [0, 0, w, h], width)):
        return {"says": "cannot tell", "why": "scan not saved whole", "lines": {}}
    im = cut.picture(sid, cut.cut(sid, {"m": ([0, 0, w, h], width)})["m"]).convert("RGB")
    g, full = np.asarray(im).min(2).astype(float), w / im.size[0]
    return judge(g, {c: np.array(p) / full for c, p in corners.items()}, frame, move)


def judge(g, q: dict, frame: list, move=(0.0, 0.0)) -> dict:
    P = np.array([q[c] for c in CORNERS])
    Q = np.array([[frame["E" in c] + move[0], frame[2 + ("N" in c)] + move[1]] for c in CORNERS])
    A = np.linalg.lstsq(np.c_[P, np.ones(4)], Q, rcond=None)[0].T
    box, m_px = [*P.min(0), *P.max(0)], 1000 * math.sqrt(abs(np.linalg.det(A[:, :2])))
    G, lines = grades(Q), {}
    for kind in (0, 1):
        for n in range(math.ceil(G[:, kind].min() / STEP), math.floor(G[:, kind].max() / STEP) + 1):
            got = offset(*looks(g, A, box, kind, n * STEP, round(REACH_M / m_px)))
            if got:
                lines[f"{('lon', 'lat')[kind]} {n * STEP:.2f}"] = {**got, "m": round(got.pop("px") * m_px)}
    sure = {k: v["m"] for k, v in lines.items() if v["seen"] >= SEEN and v["seen"] - v["next"] >= LEAD}
    far = {k: m for k, m in sure.items() if abs(m) > LIMIT_M}
    both = len({k[:3] for k in sure}) == 2
    return {"says": "objects" if far else "agrees" if both else "cannot tell", "sure": sure, "lines": lines}


def _one(job):
    key, corners, frame = job
    return key, check(key.split("/")[1], corners, frame)


def command(run: str, workers: int = 4) -> int:
    base = Path(run).resolve()
    under = [base / "second-look", base / "results"]
    if (base / "under.txt").exists():
        under.append(Path((base / "under.txt").read_text().strip()))
    own = lambda ed, m, i: json.loads(next(p for b in under if (p := b / ed / m / f"{i}.json").exists()).read_text())
    jobs = []
    for ed in ("1st", "2nd"):
        for i in sorted({p.stem for b in under for p in (b / ed / "verdict").glob("*.json")}):
            v = own(ed, "verdict", i)
            if v["answer"] and not v["declined"] and own(ed, "type", i)["answer"]["type"] != "single":
                q = {c: x["px"] for c, x in own(ed, "corners", i)["answer"].items()}
                jobs.append((f"{ed}/{i}", q, v["answer"]["frame"]))
    with Pool(workers) as pool:
        out = dict(pool.imap_unordered(_one, jobs, chunksize=4))
    (base / "line-check.json").write_text(json.dumps(out, indent=1))
    n = {s: sum(v["says"] == s for v in out.values()) for s in ("agrees", "objects", "cannot tell")}
    print(f"line check: {len(out)} placed sheets with a double or odd edge, {n}")
    for k, v in out.items():
        if v["says"] == "objects":
            print("  objects:", k, v["sure"])
    return 0


if __name__ == "__main__":
    sys.exit(command(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4))
