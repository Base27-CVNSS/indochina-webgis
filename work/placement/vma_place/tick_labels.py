"""Module 4, check: a second look at the ticks, only for a sheet whose ticks do not yet agree with its placement.
The general text reader finds the label itself, and the tick beside it. Rule: docs/research/tick-label-finder.md,
tick-combined.md."""

from __future__ import annotations
import re
import numpy as np
from PIL import Image
from . import cut, ticks, words
from .store import Sheet

ALONG, OUT, MORE, IN = 300, 200, 110, 10  # px of a crop: along the edge, outside it (more beside the map), inside it
SNAP, UP = 30, 2  # px from the label's middle to its tick; how much larger a crop is read
BOX: dict = {}


def setup(settings: dict):
    cut.tools()
    words.reader()
    BOX.update(ticks.expected(settings))


def printed(T: list) -> set:
    """A value read on one side of the sheet is looked for on both."""
    return {(r["axis"], r["value"]) for r in T if r["accepted"]}


def found(T: list) -> list[dict]:
    """The ticks to test a placement with."""
    ok = printed(T)
    return [
        {"side": r["side"], "axis": r["axis"], "target": r["value"], "pixel": r["tick"]}
        for r in T
        if r["tick"] and (r["axis"], r["value"]) in ok
    ]


def label_at(text: dict, axis: str, value: float) -> float | None:
    """Where the label of this value stands along the edge (px of the crop), between its grades and its minutes, or
    None."""
    whole, part = str(int(value)), f"{round((value % 1) * 100):02d}"
    lines = [(t, b) for t, b in zip(text["lines"], text["boxes"])]
    bare = [(t.replace(" ", ""), b) for t, b in lines]
    if axis == "longitude":
        for t, b in lines:  # in one box: 115G40' (the G may read as 6, 9, C, ° or a comma)
            if m := re.search(rf"{whole}\D?.?\D?{part}", t):
                k = m.end() - len(part)
                return (b[0] + (b[2] - b[0]) * k / max(1, len(t))) / UP
        for t, b in bare:  # or in two, side by side
            if not re.search(rf"{whole}\D?.?$", t):
                continue
            for t2, b2 in bare:
                level = abs((b2[1] + b2[3]) - (b[1] + b[3])) < 30 * UP
                if b2 is not b and re.match(rf"^\D?{part}", t2) and 0 <= b2[0] - b[2] < 40 * UP and level:
                    return (b[2] + b2[0]) / 2 / UP
        return None
    for t, b in bare:  # the grades above the minutes
        if not re.match(rf"^\D?{whole}", t):
            continue
        for t2, b2 in bare:
            level = abs((b2[0] + b2[2]) - (b[0] + b[2])) < 60 * UP
            if b2 is not b and re.match(rf"^\D?{part}", t2) and -15 * UP <= b2[1] - b[3] < 30 * UP and level:
                return (b[3] + b2[1]) / 2 / UP
    for t, b in bare:  # or both on one line
        if re.search(rf"^\D?{whole}\D?.?\D?{part}", t):
            return (b[1] + b[3]) / 2 / UP
    return None


def look(picture, cuts: dict, q: dict, box: dict, values: list) -> list[dict]:
    """values: [(side, axis, value)]. The ticks whose label is found, each with its pixel."""
    out, sides = [], {}
    for side, axis, v in values:
        if side not in sides:
            sides[side] = ticks.Side(picture, cuts[f"edge_{side}"], side, q, box)
        S = sides[side]
        d, near = S.dark, S.place(v)
        rim, beyond = S.rim(near), OUT + (0 if S.level else MORE)
        p0, p1 = max(0, round(near) - ALONG), min(d.shape[0], round(near) + ALONG)
        crop = ticks.upright(d[p0:p1, max(0, round(rim) - beyond) : min(d.shape[1], round(rim) + IN)], side)
        if min(crop.shape) < 40:
            continue
        at = label_at(words.page(ticks.as_picture(crop, UP, Image.LANCZOS)), axis, v)
        if at is None:
            continue
        k = int(round(at))
        dark = np.round(d[p0:p1, max(0, round(rim) - 22) : max(1, round(rim) - 5)].mean(1).astype(float), 1)
        a, b = max(0, k - SNAP), min(len(dark), k + SNAP + 1)
        if b > a and dark[a:b].max() >= ticks.DARK:
            k = a + int(np.argmax(dark[a:b]))
        out.append({"side": side, "axis": axis, "target": v, "pixel": S.pixel(p0 + k)})
    return out


def one(s: Sheet):
    T = s.get("ticks")["answer"]
    if ticks.verdict(s.get("place")["answer"]["gcps"], found(T)) == "pass":
        return None, None
    k = s.get("cut")["answer"]["cuts"]
    q = {c: v["px"] for c, v in s.get("corners")["answer"].items()}
    ok = printed(T)
    values = [(r["side"], r["axis"], r["value"]) for r in T if (r["axis"], r["value"]) in ok]
    return look(lambda c: cut.picture(s.id, c), k, q, BOX[s.id], values), None
