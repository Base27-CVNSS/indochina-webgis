"""Module 5, second way in, for a sheet that `decide` stopped on its ticks: the print itself says where it is. Rule:
docs/research/recover-62.md.

the cell the print names    the grades name another cell than the catalogue: the sheet is tried there, and has to pass every
                            check there, the ticks first
                            and the map has to go on into the sheets around it: a printed grade can be wrong too
the neighbours              the map goes on into the sheets around the catalogue's cell (`joins`)
the printed km              double sheets: the frame from the km numbers at the corners, if it is the catalogue's cell
Every other sheet keeps the answer of `decide`."""

from __future__ import annotations
from . import check, cut, decide, grid, place, ticks
from .shape import GRADE, HIGH, ORIGIN, PARIS, WIDE
from .store import Sheet

TICKS = {"S12", "S20"}
CELL = TICKS | {"S7", "S19"}  # what a wrong cell in the catalogue sets off


def setup(settings: dict):
    from . import tick_reader

    cut.tools()
    decide.setup(settings)
    ticks.NET = tick_reader.load()


def box_of(x: float, y: float) -> dict:
    """The edges of a cell in grades, as the catalogue's record has them."""
    at = {
        (i, j): grid.TO_DEGREES.transform((x + WIDE * i) * 1000, (y + HIGH * j) * 1000)
        for i in (0, 1)
        for j in (0, 1)
    }
    lon = lambda i: (sum(at[i, j][0] for j in (0, 1)) / 2 - PARIS) / GRADE
    lat = lambda j: sum(at[i, j][1] for i in (0, 1)) / 2 / GRADE
    return {"west": lon(0), "east": lon(1), "south": lat(0), "north": lat(1)}


def at_cell(s: Sheet, said: list) -> tuple[dict, list[str]]:
    """(the placement in the cell the print names, why not)"""
    first, corners, scale = s.get("decide")["answer"], s.get("corners")["answer"], s.get("scale", "series")["answer"]
    q = {c: v["px"] for c, v in corners.items()}
    cell = {**decide.CELLS[s.id], "x_left": said[0], "y_bottom": said[1]}
    p = {**first, **place.place(cell, q, scale["scale_km"], None, place.width(q, scale["shape"]))}
    T = ticks.look(
        lambda c: cut.picture(s.id, c), s.get("cut")["answer"]["cuts"], q, box_of(*said), s.get("ticks")["settings"]
    )
    ev = decide.evidence(s)
    tries: dict = {}
    for r in T:
        if r["accepted"] is not None:
            n = tries.setdefault(r["axis"], [0, 0])
            n[0], n[1] = n[0] + r["accepted"], n[1] + 1
    ok = {(r["axis"], r["value"]) for r in T if r["accepted"]}
    found = [
        {"axis": r["axis"], "target": r["value"], "pixel": r["tick"]}
        for r in T
        if r["tick"] and (r["axis"], r["value"]) in ok
    ]
    ev |= {
        "tick_tries": tries,
        "ticks": sorted(ok),
        "tick_frame": check.tick_frame(p["gcps"], found, None),
        "diagram_mismatch": None,
    }
    return p, decide.weigh(corners, ev, p, scale["shape"], cell, s.get("decide")["settings"])[0]


def one(s: Sheet):
    r = s.get("decide")
    a, why = r["answer"], r["declined"]
    if not why:
        return a, None
    codes = {w.split()[0] for w in why.split("; ")}
    said, cell = s.get("check")["answer"]["printed_cell"], decide.CELLS[s.id]
    around = s.get("joins", "series")["answer"].get(s.id, {})
    elsewhere = said and (abs(said[0] - cell["x_left"]) >= 1 or abs(said[1] - cell["y_bottom"]) >= 1)
    if elsewhere and codes <= CELL:
        p, no = at_cell(s, said)
        by = around.get("print", {})
        if not (by.get("backed") or by.get("chosen")):
            no = [*no, "the neighbours do not back this cell"]
        if not no:
            return {**p, "signals": [], "by": "the cell the print names", "stopped": why}, None
        return {**a, "tried": {"cell": said, "why not": no}}, why
    if not elsewhere and codes <= TICKS and s.get("type")["answer"]["type"] == "double":
        p = s.get("own_print")
        if not p["declined"] and p["answer"]["how"].startswith("print and catalogue"):
            x0, x1, y0, y1 = p["answer"]["frame"]["frame_km"]
            km = [x0 + ORIGIN[0], x1 + ORIGIN[0], y0 + ORIGIN[1], y1 + ORIGIN[1]]
            return {
                **a,
                "frame_km": km,
                "gcps": p["answer"]["gcps"],
                "rule": p["answer"]["how"],
                "signals": [],
                "by": "the printed km",
                "stopped": why,
            }, None
    if not elsewhere and codes <= TICKS and around.get("catalogue", {}).get("backed"):
        return {**a, "signals": [], "by": "the neighbours", "stopped": why}, None
    return a, why
