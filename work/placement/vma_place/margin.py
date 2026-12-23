"""Module 3, read: the text above the map. Sheet number, names, who surveyed it; and where the neighbour diagram
stands."""

from __future__ import annotations
import re
from . import cut, words
from .store import Sheet

PAT = re.compile(r"N\s*[°º•·:=?.!oO0]?\s*([0-9IlOo]{1,3})\s*(b|bis)?\s*([WE])?(?![0-9a-z])")
FIX = str.maketrans({"I": "1", "l": "1", "O": "0", "o": "0"})


def sheet_number(lines: list) -> dict | None:
    """The number in the line that names the series: INDOCHINE ... N° 112 b W."""
    for t in lines:
        mi = re.search(r"IND[O0]", t, re.I)
        if mi:
            k = t.upper().rfind("N", mi.end())  # the N of N° after INDOCHINE ... F^lle
            m = PAT.search(t[k:]) if k >= 0 else None
            if m:
                num = m.group(1).translate(FIX)
                if num.isdigit() and 1 <= int(num) <= 300:
                    return {"number": int(num), "b": bool(m.group(2)), "half": m.group(3), "from": t}
    return None


def setup(settings: dict):
    cut.tools()
    words.reader()


def look(im) -> dict:
    t = words.page(im)
    return {**t, "number": sheet_number(t["lines"])}


def one(s: Sheet):
    return look(cut.picture(s.id, s.get("cut")["answer"]["cuts"]["margin"])), None
