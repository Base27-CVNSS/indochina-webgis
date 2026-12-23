"""Module 5: place the sheet, or ask a person? Rules only; no scan is opened and no answer key is read.

Cut-offs are settings. What each signal means: STAGE_OF in reasons.py.
A declined sheet keeps the placement it would have had, for the person who looks at it."""

from __future__ import annotations
import math
from . import reasons
from .grid import load_cells
from .shape import HIGH, WIDE, height_over_width, uneven
from .store import Sheet

CELLS: dict = {}
HARD = ("S3", "S10", "S11b", "S12", "S20", "S21")  # these stop a sheet even when the printed cell agrees


def setup(settings: dict):
    CELLS.update(load_cells())


def signals(*a) -> list[str]:
    """Why this sheet goes to a person. Empty: place it."""
    return weigh(*a)[0]


def weigh(corners: dict, ev: dict, p: dict, shape: float, cell: dict, cfg: dict) -> tuple[list[str], list[str]]:
    """(why this sheet goes to a person, warnings that the printed cell overruled)"""
    q = {c: v["px"] for c, v in corners.items()}
    x0, x1, y0, y1 = p["frame_km"]
    out = []
    if any(v["why"].startswith("none") for v in corners.values()):
        out.append("S3 corner declined")
    w, h = ev["ruler_km"]
    if w is not None and (abs(w - WIDE) > cfg["ruler_km"] or (h is not None and abs(h - HIGH) > cfg["ruler_km"])):
        out.append("S6 grid ruler")
    if ev["diagram_mismatch"]:
        out.append("S7 catalogue mismatch")
    if ev["scan_px"] and any(
        min(x, y, ev["scan_px"][0] - x, ev["scan_px"][1] - y) < cfg["cut_px"] for x, y in q.values()
    ):
        out.append("S8 scan cut")
    if ev["whole_sheet"]:
        out.append("S9 whole sheet")
    if uneven(q, cfg["sides"], cfg["skew"]):
        out.append("S10 opposite sides")
    tries = ev["tick_tries"]
    if any(
        tries.get(a, [0, 0])[1] >= cfg["tick_tries"] and tries[a][0] == 0 and tries.get(o, [0, 0])[0] >= 1
        for a, o in (("longitude", "latitude"), ("latitude", "longitude"))
    ):
        out.append("S12 ticks vs catalogue")
    if abs(height_over_width(q) / (shape * ((y1 - y0) / (x1 - x0))) - 1) > cfg["shape"]:
        out.append("S11b shape vs record")
    off_box = [c for c, b in (ev.get("km_box") or {}).items() if b and math.dist(b["px"], q[c]) > cfg["box_px"]]
    if off_box:
        out.append("S21 corner vs km box: " + " ".join(off_box))
    soft = bool(out)
    if cfg["tick_check"] and ev["tick_frame"] != "pass":
        out.append(f"S20 ticks vs frame: {ev['tick_frame']}")
    if any(x.split()[0] in HARD for x in out):
        return out, []
    said = ev["printed_cell"]
    if said is not None:  # the print names a cell: it decides
        if abs(said[0] - cell["x_left"]) < 1 and abs(said[1] - cell["y_bottom"]) < 1:
            return [], out
        return ["S19 print contradicts catalogue cell"], []
    if soft:
        return out, []
    backed = len({a for a, _ in ev["ticks"]}) == 2 or (not ev["name_twice"] and ev["diagram_mismatch"] is False)
    return ([] if backed else ["S18 no support in print"]), []


def evidence(s: Sheet) -> dict:
    """What the checks say."""
    return {
        **s.get("check")["answer"],
        "diagram_mismatch": s.get("neighbours", "series")["answer"].get(s.id),
        "name_twice": s.get("place")["answer"]["name_twice"],
        "km_box": s.get("km_box")["answer"],
    }


def one(s: Sheet):
    p = s.get("place")["answer"]
    why, overruled = weigh(
        s.get("corners")["answer"],
        evidence(s),
        p,
        s.get("scale", "series")["answer"]["shape"],
        CELLS[s.id],
        s.settings,
    )
    said = {"overruled": overruled} if overruled else {}
    return {**p, "signals": why, **said}, "; ".join(why) or None


def routing(results: list[dict]) -> dict:
    """All decisions in the old runner's form, for the report and for comparisons."""
    out: dict = {"placed": {}, "to_person": {}}
    for r in results:
        a = r["answer"]
        key = f"{a['name']} [{r['sheet'][:8]}]" if a["name_twice"] else a["name"]
        if a["signals"]:
            out["to_person"][key] = reasons.to_person(a["signals"])
        else:
            out["placed"][key] = {"sheet": r["sheet"], "gcps": a["gcps"], "how": "automatic"}
    return out
