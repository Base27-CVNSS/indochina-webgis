"""Module 4, check: does what is printed on the sheet agree with where it was put? Each check is a witness; `decide`
weighs them.

tick_frame    do the printed grade ticks lie where the placement puts them?            wrong frame, wrong cell
printed_cell  which cell do the printed grades and km values name, with no hint?       wrong cell
ruler_km      how wide and high is the frame, by its own km grid?                      wrong frame
whole_sheet   does the diagram say this is an undivided sheet?                         wrong cell
key           which sheet, among which neighbours, does the diagram say this is?       compared across sheets in
              `neighbours`
None of them sees a wrong origin: the print carries the survey's own origin. That needs the ground (docs/research)."""

from __future__ import annotations
import math
import numpy as np
from . import cut, diagram_key, tick_labels, ticks
from .diagram_shapes import glyphs
from .paths import resolve
from .print_cell import printed_cell
from .store import Sheet

M = None


def setup(settings: dict):
    global M
    cut.tools()
    with np.load(resolve(settings["letters"])) as z:
        M = {k: z[k] for k in z.files}


def tick_frame(gcps: list, first: list, second: list | None) -> str:
    """S20: pass when either look at the ticks agrees."""
    v = ticks.verdict(gcps, first)
    return "pass" if second and v != "pass" and ticks.verdict(gcps, second) == "pass" else v


def grid_gaps(picture, corner: str, at: list) -> dict:
    """Distances between the printed km lines inside the map, in one corner window. at: the corner in that window."""
    a = np.asarray(picture.convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    ink = ((np.minimum(r, b) - g) > 6) & (a.mean(2) < 200)
    cx, cy = (int(v) for v in at)
    out = {}
    inside = ink[
        slice(cy + 15, 600) if "N" in corner else slice(0, max(cy - 15, 0)),
        slice(0, max(cx - 15, 0)) if "E" in corner else slice(cx + 15, 600),
    ].astype(float)
    if inside.size == 0:
        return out
    for ax, p in (("x", inside.mean(0)), ("y", inside.mean(1))):
        p = np.convolve(p, np.ones(3) / 3, "same")
        runs = []
        for i in range(1, len(p) - 1):
            if not (p[i] > 0.3 and p[i] >= p[i - 1] and p[i] >= p[i + 1]):
                continue
            if runs and i - runs[-1][-1] <= 6:
                runs[-1].append(i)
            else:
                runs.append([i])
        at_ = [float(np.mean(v)) for v in runs]
        out[ax] = [v - u for u, v in zip(at_, at_[1:]) if 80 <= v - u <= 160]
    return out


def ruler(windows: dict, boxes: dict, q: dict) -> list:
    """[width, height] of the frame in km, or None where the grid is not printed or not even."""
    got = {"x": [], "y": []}
    for c in ("NW", "NE", "SW", "SE"):
        for ax, v in grid_gaps(windows[c], c, [q[c][0] - boxes[c][0], q[c][1] - boxes[c][1]]).items():
            got[ax] += v
    side = lambda a, b: math.dist(q[a], q[b])
    px = {"x": (side("NE", "NW") + side("SE", "SW")) / 2, "y": (side("SW", "NW") + side("SE", "NE")) / 2}
    return [
        round(px[k] / float(np.median(v)), 3) if len(v) >= 2 and np.ptp(v) < 0.1 * np.median(v) else None
        for k, v in got.items()
    ]


def half_printed(lines: list) -> str | None:
    return next(
        ("W" if x.strip().lower() == "ouest" else "E" for x in lines if x.strip().lower() in ("ouest", "est")), None
    )


def whole_sheet(picture, boxes: list, margin: dict) -> bool:
    """S9: the sheet's own box in the diagram has one line of text, and no half is printed."""
    t = margin["number"]
    own = [b for b in boxes if abs(b["dc"]) < 0.3 and abs(b["dr"]) < 0.3]
    if not t or t.get("half") or half_printed(margin["lines"]) or not own:
        return False
    a = np.asarray(picture.convert("RGB"))
    x0, y0, x1, y1 = own[0]["bbox"]
    return bool(glyphs(a[y0 + 2 : y1 - 2, x0 + 2 : x1 - 2])["lines"] == 1)


def one(s: Sheet):
    k = s.get("cut")["answer"]
    q = {c: v["px"] for c, v in s.get("corners")["answer"].items()}
    T, second = s.get("ticks")["answer"], s.get("tick_labels")["answer"]
    d, m = s.get("diagram")["answer"], s.get("margin")["answer"]
    pic = cut.picture(s.id, d["cut"])
    tries: dict = {}
    for r in T:
        if r["accepted"] is not None:
            n = tries.setdefault(r["axis"], [0, 0])
            n[1] += 1
            n[0] += r["accepted"]
    w = {c: k["cuts"][f"window_{c}"] for c in q}
    return {
        "scan_px": k["scan"],
        "tick_tries": tries,
        "ticks": [[r["axis"], r["value"]] for r in T if r["accepted"]],
        "tick_frame": tick_frame(s.get("place")["answer"]["gcps"], tick_labels.found(T), second),
        "printed_cell": printed_cell(q, s.get("grades")["answer"], s.get("strip_text")["answer"]),
        "ruler_km": ruler({c: cut.picture(s.id, v) for c, v in w.items()}, {c: v["box"] for c, v in w.items()}, q),
        "whole_sheet": whole_sheet(pic, d["boxes"], m),
        "key": diagram_key.key(pic, d["boxes"], m["number"], half_printed(m["lines"]), M),
    }, None
