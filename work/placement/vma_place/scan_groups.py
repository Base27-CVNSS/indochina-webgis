"""After the corners, before any decision: the scan groups (metres per scan pixel) measured from the run's own corners,
and each sheet's size label. Rule: docs/research/scale-universal.md. Any series: only its profile's cell size is used.

    VMA_RESULTS=... python3 -m vma_place.scan_groups OUT.json"""

from __future__ import annotations
import json, statistics, sys
from pathlib import Path
from . import modules, store
from .shape import SERIES, sides, uneven
from .witnesses import NEAR

SAME, GAP, LEAST = 0.02, 0.02, 3  # across = down; a new group; sheets in a group


def measure(q: dict, cell: list) -> dict:
    t, b, l, r, *_ = sides(q)
    return {"across": 1000 * cell[0] / ((t + b) / 2), "down": 1000 * cell[1] / ((l + r) / 2), "px": [(t + b) / 2, (l + r) / 2]}


def groups(values: list[float]) -> list[dict]:
    v, out, now = sorted(values), [], []
    for x in v:
        if now and x / now[-1] - 1 > GAP:
            out.append(now); now = []
        now.append(x)
    out.append(now)
    return [{"m_px": round(statistics.median(g), 3), "lo": round(g[0], 3), "hi": round(g[-1], 3), "n": len(g)} for g in out if len(g) >= LEAST]


def label(m: dict, G: list[dict], cell: list) -> str:
    fits = lambda x: any(g["lo"] * (1 - NEAR) <= x <= g["hi"] * (1 + NEAR) for g in G)
    a, d = m["across"], m["down"]
    if fits(a) and fits(d) and abs(a / d - 1) <= SAME:
        return "one cell"
    if fits(d):
        w = m["px"][0] * d / 1000
        return "two cells wide" if abs(w / (2 * cell[0]) - 1) <= SAME else f"width {w:.1f} km"
    if fits(a):
        return f"height {m['px'][1] * a / 1000:.1f} km"
    return "fits no scan group"


def main(out: str):
    cell, cfg = SERIES["cell_km"], {"sides": 0.0045, "skew": 0.01}
    M, ok = {}, []
    for ed in ("1st", "2nd"):
        for i in modules.sheets(modules.edition(ed), None):
            r = store.load(ed, "corners", i)
            if not r or not r["answer"]:
                continue
            q = {c: v["px"] for c, v in r["answer"].items()}; m = measure(q, cell)
            m["rectangle"] = not uneven(q, cfg["sides"], cfg["skew"]) and not any(v["why"].startswith("none") for v in r["answer"].values())
            M[f"{ed}/{i}"] = m
            if m["rectangle"] and abs(m["across"] / m["down"] - 1) <= SAME:
                ok.append(m["down"])
    G = groups(ok)
    for m in M.values():
        m["size"] = label(m, G, cell) if m["rectangle"] else "corners not a rectangle"
        m.update(across=round(m["across"], 3), down=round(m["down"], 3), px=[round(x, 1) for x in m["px"]])
    Path(out).write_text(json.dumps({"about": __doc__.split("\n\n")[0], "cell_km": cell, "from_sheets": len(ok), "groups": G, "sheets": M}, indent=1))
    print("groups:", G); print("labels:", {k: sum(m["size"] == k for m in M.values()) for k in sorted({m["size"] for m in M.values()})})


if __name__ == "__main__":
    main(sys.argv[1])
