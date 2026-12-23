"""Which sheet does the neighbour diagram say this is? Pure functions, moved unchanged in effect out of
diagram_fit_561.py,
diagram_letters_561.py and margin_cell3_561.py (their tests: old_runner/notes/PLAN-100k.md, diagram reader amendment)."""

from __future__ import annotations
import re
from collections import defaultdict
from .diagram_shapes import boxes as ruled, glyphs
from .shape import HIGH, WIDE

NEED = 5
FIX = str.maketrans({"I": "1", "l": "1", "|": "1", "!": "1", "O": "0", "o": "0", "D": "0"})


def number(text: str) -> str | None:
    m = re.search(r"\d{1,3}", text.translate(FIX))
    return m.group(0) if m else None


def cells(boxes: list) -> dict:
    """{(column, row): number read} for the boxes of usual size next to the sheet's own."""
    out = {}
    for b in boxes:
        c, r = round(b["dc"]), round(b["dr"])
        if (
            abs(b["dc"] - c) < 0.3
            and abs(b["dr"] - r) < 0.3
            and -1 <= c <= 1
            and -1 <= r <= 1
            and 0.8 <= b["w_units"] <= 1.25
            and 0.8 <= b["h_units"] <= 1.25
        ):
            out[c, r] = number(b.get("text", ""))
    return out


def expected(n: int, h: str, a: int, b: int, dc: int, dr: int, var: str) -> tuple:
    """Number and half of a neighbour, if this sheet is (n, h), with a and b numbers to the row above and below.
    var: std; Wb, the left neighbour has the same number; Eb, the right one has."""
    m = n + {-1: -a, 0: 0, 1: b}[dr]
    if h == "W":
        return {-1: (m if var == "Wb" else m - 1, "E"), 0: (m, "W"), 1: (m, "E")}[dc]
    return {-1: (m, "W"), 0: (m, "E"), 1: (m if var == "Eb" else m + 1, "W")}[dc]


def fit(boxes: list, title: int | None, half: str | None) -> dict | None:
    """The one sheet that explains the numbers in the boxes, or None. The title line votes once for the number and
    once for the half."""
    C = cells(boxes)
    if not C:
        return None
    ns = {
        int(v) + d
        for v in C.values()
        if v
        for d in (-14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -1, 0, 1, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14)
        if 1 <= int(v) + d <= 240
    } | ({title} if title else set())
    res = []
    for n in ns:
        for h, var in (("W", "std"), ("E", "std"), ("W", "Wb"), ("E", "Eb")):
            for a in range(5, 15):
                for b in range(5, 15):
                    good = bad = 0
                    up = down = False
                    for (dc, dr), v in C.items():
                        if not v:
                            continue
                        e = str(expected(n, h, a, b, dc, dr, var)[0])
                        if v == e:
                            good += 1
                            up |= dr == -1
                            down |= dr == 1
                        elif v not in e:
                            bad += 1
                    res.append(
                        (good + ((title == n) + (half == h) if title or half else 0), -bad, n, h, a, b, up, down, var)
                    )
    if not res:
        return None
    res.sort(reverse=True)
    sc, nbad, n, h, a, b, up, down, var = res[0]
    if sc < NEED or -nbad > 1:
        return None
    ties = [r for r in res if r[:2] == res[0][:2]]
    if any((r[2], r[3]) != (n, h) for r in ties):
        return None
    rows = (
        {0}
        | ({-1} if up and all(r[4] == a for r in ties) else set())
        | ({1} if down and all(r[5] == b for r in ties) else set())
    )
    one = len({r[8] for r in ties}) == 1
    lab = {}
    for x in boxes:
        c = round(x["dc"]), round(x["dr"])
        if (
            c in C
            and c[1] in rows
            and (c[0] == 0 or one)
            and (c == (0, 0) or re.search(r"[0-9Il|O$S]", x.get("text", "")))
        ):
            lab[c] = expected(n, h, a, b, *c, var)
    return {"n": n, "h": h, "labels": lab}


def lower_glyph(a, box: dict):
    """The bottom line of a box as a 20 x 20 ink picture; None if the box has one line only (a whole sheet)."""
    import numpy as np
    from PIL import Image

    x0, y0, x1, y1 = box["bbox"]
    c = a[y0:y1, x0:x1].mean(2)
    h, w = c.shape
    pad = max(3, w // 12)
    c = c[pad : h - pad, pad : w - pad]
    h, w = c.shape
    ink = c < min(np.median(c) - 45, 170)
    rows = ink.sum(1)
    if not rows.any():
        return None
    mid = range(int(h * 0.35), int(h * 0.7))
    cut = min(mid, key=lambda r: rows[r]) if len(mid) else h // 2
    lower = ink[cut:]
    if lower.sum() < 15 or rows[cut] > w * 0.15:
        return None
    ys, xs = np.where(lower)
    g = lower[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1].astype(float)
    if g.shape[0] < h * 0.12:
        return None
    v = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((20, 20), Image.BILINEAR), float).ravel() / 255
    return np.r_[v, g.shape[1] / g.shape[0]]


def letter(f, M) -> str | None:
    """W or E, by the nearer mean picture; None when it is close."""
    import numpy as np

    z = (f - M["mu"]) / M["sd"]
    w, e = np.linalg.norm(z - M["W"]), np.linalg.norm(z - M["E"])
    return ("W" if w < e else "E") if abs(w - e) >= 4 else None


def key(picture, boxes: list, title: dict | None, half: str | None, M) -> dict | None:
    """{own: [number, b, half], neighbours: [[column, row, number, b, half]]}. boxes: as read by the module
    `diagram`. None: abstain."""
    import numpy as np

    f = fit(boxes, (title or {}).get("number"), half)
    if not f:
        return None
    a = np.asarray(picture.convert("RGB"))
    raised, lab, agree, against = defaultdict(list), {}, 0, 0
    for x in ruled(a):
        x0, y0, x1, y1 = x["bbox"]
        g = glyphs(a[y0 + 2 : y1 - 2, x0 + 2 : x1 - 2])
        c = round(x["dc"]), round(x["dr"])
        raised[c[0]].append(g["b"])
        y = f["labels"].get(c)
        if not y or g["lines"] == 1:
            continue  # one line: a whole sheet, no half
        z = lower_glyph(a, x)
        t = letter(z, M) if z is not None else None
        if t:
            agree += t == y[1]
            against += t != y[1]
        lab[c] = y
    if against > agree or (title and title.get("number") and title["number"] != f["n"]):
        return None  # the letters or the title say otherwise
    b = {c: sum(v) >= 2 for c, v in raised.items()}
    own = bool((title or {}).get("b")) or b.get(0, False)
    return {
        "own": [f["n"], own, f["h"]],
        "neighbours": [[*c, n, b.get(c[0], False) if c[0] else own, h] for c, (n, h) in lab.items() if c != (0, 0)],
    }


def mismatch(keys: dict, cells: dict) -> dict:
    """{sheet: True or False} where two neighbours or more name one cell and none names another. keys: {sheet: key}.
    cells: {sheet: (x, y) km}."""
    who = defaultdict(list)
    for s, k in keys.items():
        who[tuple(k["own"])].append(s)
    out = {}
    for s, k in keys.items():
        votes = []
        for dc, dr, *n in k["neighbours"]:
            m = [t for t in who.get(tuple(n), []) if t != s]
            if len(m) == 1:
                votes.append((cells[m[0]][0] - WIDE * dc, cells[m[0]][1] + HIGH * dr))
        if len(votes) >= 2 and len(set(votes)) == 1:
            out[s] = votes[0] != tuple(cells[s])
    return out
