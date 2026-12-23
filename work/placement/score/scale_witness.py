"""Test of the scale witness (rule: docs/research/scale-witness.md): false alarms on placed sheets, planted wrong sizes.

    PYTHONPATH=work/placement python3 work/placement/score/scale_witness.py"""

import json
from pathlib import Path
from vma_place.witnesses import WITNESSES, shape
from vma_place.paths import REPO

RUNS = REPO / "work/placement/runs"; A, B = RUNS / "modules-2026-12-21-a", RUNS / "modules-2026-12-21-b"
CFG = {"scale_m_px": [8.47, 14.3], "scale_tol": 0.05, "scale_xy": 0.02}
rd = lambda p: json.loads(Path(p).read_text())
LOOKED = {"Phu - Diên (W)", "Tourane (W)", "Phu Diên Châu (W)", "Siem Réap (E)"}   # left-25-help.md, placed with help by a look


def frame_of(v):
    a = v["answer"] or {}; f = a.get("frame") or a.get("nearest")
    return f.get("frame") if isinstance(f, dict) else f


def corners(folder, ed, i):
    for d in (folder, A / "results"):
        p = d / ed / "corners" / f"{i}.json"
        if p.exists(): return {c: v["px"] for c, v in rd(p)["answer"].items()}


def placed():
    """(name, how, edition, frame, corners) for the 517 of run b and the 29 placed with help."""
    out = []; names = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]
    for ed in ("1st", "2nd"):
        for p in (B / "results" / ed / "verdict").glob("*.json"):
            v = rd(p)
            if not v["declined"]: out.append((names[p.stem], "run b", ed, frame_of(v), corners(B / "results", ed, p.stem)))
    helped = [l.split("\t") for l in (A / "with-help.tsv").read_text().splitlines()[1:]]
    helped += [[i, n, ed, "", "look"] for i, n in names.items() for ed in ("1st", "2nd") if n in LOOKED and (B / "results" / ed / "verdict" / f"{i}.json").exists() and rd(B / "results" / ed / "verdict" / f"{i}.json")["declined"]]
    helped += [[i, n, "1st", "", "numbers"] for i, n in names.items() if n == "Phan - Rang (E)"]
    for i, n, ed, _, how, *_ in helped:
        for folder in (A / "helped", A / "helped-left", B / "results"):
            p = folder / ed / "verdict" / f"{i}.json"
            if p.exists() and (f := frame_of(rd(p))) and (folder == B / "results" or not rd(p)["declined"]):
                out.append((n, "help: " + how, ed, f, corners(folder, ed, i))); break
    return out


def main():
    import sys
    G = json.loads(Path(sys.argv[1]).read_text())["groups"] if len(sys.argv) > 1 else None  # a run's scan-groups.json
    print("groups:", [g["m_px"] for g in G] if G else CFG["scale_m_px"])
    ask = WITNESSES["scale"].ask; P = placed(); alarms = [(n, how, f) for n, how, ed, f, q in P if ask(f, {"corners": q, "cfg": CFG, "groups": G}) is False]
    print(len(P), "placed sheets (517 run b + with help):", len(alarms), "objections", alarms)
    kinds = {"twice as wide": (2, 1), "half as wide": (0.5, 1), "twice as tall": (1, 2), "half as tall": (1, 0.5), "both twice": (2, 2)}
    for k, (sx, sy) in kinds.items():
        caught = caught_shape = 0
        for n, how, ed, f, q in P:
            g = [f[0], f[0] + (f[1] - f[0]) * sx, f[2], f[2] + (f[3] - f[2]) * sy]; e = {"corners": q, "cfg": CFG, "groups": G}
            caught += ask(g, e) is False
        print(f"{k:14} caught {caught} of {len(P)} ({100 * caught / len(P):.1f}%)")


if __name__ == "__main__":
    main()
