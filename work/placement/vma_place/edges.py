"""Module 4, check, across sheets, for `judge`: the sheets its first pass stopped, against those it placed (joins.py)."""

from __future__ import annotations
from . import cut, joins
from .joins import setup  # noqa: F401
from .store import Sheet


def one(s: Sheet):
    """{stopped sheet: [{cell, score, neighbours, best, backed, chosen}]}, one for each claim of one cell"""
    at, claims, seen = {}, {}, {}
    for i in s.ids:
        r = s.get("judge", i)
        a = r["answer"]
        if not r["declined"]:
            if joins.standard(a["frame"]):
                at.setdefault((a["frame"][0], a["frame"][2]), []).append(i)
        else:  # only cells that something backs
            F = [c["frame"] for c in a["claims"] if c["agree"] and joins.standard(c["frame"])]
            if F:
                claims[i] = {str(n): (f[0], f[2]) for n, f in enumerate(F)}

    def edge(i, side):
        if (i, side) not in seen:
            q = {c: v["px"] for c, v in s.get("corners", i)["answer"].items()}
            seen[i, side] = joins.crossing(lambda c: cut.picture(i, c), s.get("cut", i)["answer"]["cuts"], q, side)
        return seen[i, side]

    return {i: list(v.values()) for i, v in joins.judge(edge, claims, at).items()}, None
