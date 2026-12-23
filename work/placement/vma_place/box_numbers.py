"""Module 3, read, double sheets: the two km numbers beside each corner, read in the strip where they are printed.

No text finder: it missed half of them. Each strip is read three ways (as it is, without the arrows' end, without
anything that touches the
edge) and the readings vote. No expected value. Rule: docs/research/double-print-build.md."""

from __future__ import annotations
import re
from collections import defaultdict
from . import cut
from .shape import sides
from .store import Sheet

LONG, DEEP, ARROW = 152, 56, 34  # px of a strip at the usual scan resolution, and of the arrows at its inner end
HALF = (12, 37, 62, 87)  # an edge on half a km ends so: 12.5, 37.5, 62.5, 87.5
FLOOR, LEAD = 0.8, 1.5  # least summed score, and lead over the next value
R = None


def setup(settings: dict):
    global R
    from paddleocr import TextRecognition

    cut.tools()
    R = TextRecognition(model_name="PP-OCRv5_mobile_rec")


def km(text: str) -> float | None:
    """What a strip says. The K is small and raised, often lost or read as another sign, so it is not required."""
    t = re.sub(r"[\s.,:;'\u2019\u00b7\u00b0\"*`\-_/()]", "", text)
    t = re.sub("[Oo]", "0", re.sub("[Il|]", "1", re.sub("Z", "7", t)))
    t = re.sub(r"[Kk][Mm][Ss]?$", "K", t)  # K, km or kms
    if re.match(r"0\d", t):
        return None  # no km number starts so: a 600 read as 000
    if m := re.fullmatch(r"(\d{3})500\D?", t):
        return int(m[1]) + 0.5  # 654K,500 with its K and comma lost
    if m := re.fullmatch(r"(1[0-8][05]0)\D{0,2}", t):
        return float(m[1])  # 1150, 1200: counted from the false origin
    if m := re.fullmatch(r"(\d{1,3})\D500\D?", t):
        return int(m[1]) + 0.5
    m = re.fullmatch(r"(\d{1,3})\D{1,2}(5|50|500)\D?", t) or re.fullmatch(r"(\d{2,3})(5|50|500)", t)
    if m and int(m[1]) % 100 in HALF and (m[2] != "5" or len(m[1]) == 3 or re.search(r"\D", t)):
        return int(m[1]) + 0.5
    m = re.fullmatch(r"(\d{1,3})\D{0,2}", t) or re.fullmatch(r"(\d{3})\d", t) or re.fullmatch(r"(\d0|\d5)[45]", t)
    return float(int(m[1])) if m else None


def vote(reads: list) -> float | None:
    w: dict = defaultdict(float)
    for text, score in reads:
        if (v := km(text)) is not None:
            w[v] += score
    r = sorted(w.items(), key=lambda x: -x[1])
    return r[0][0] if r and r[0][1] >= FLOOR and (len(r) == 1 or r[0][1] > LEAD * r[1][1]) else None


def strip(im, corner: str, x: float, y: float, k: float, level: bool):
    """The band outside the corner that holds one number, turned to read from left to right. k: scan size against the
    usual."""
    from PIL import Image

    w, n, long, deep = "W" in corner, "N" in corner, LONG * k, DEEP * k
    dx, dy = (long, deep) if level else (deep, long)
    a, b = (x - dx, x - 2) if w else (x + 2, x + dx)
    e, f = (y - dy, y - 2) if n else (y + 2, y + dy)
    p = im.crop(tuple(int(round(v)) for v in (a, e, b, f)))
    return p if level else p.transpose(Image.ROTATE_270 if w else Image.ROTATE_90)


def clean(p):
    """The strip without anything that touches its edge: frame lines, arrows, the other number."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage as nd

    g = np.asarray(p.convert("L"), float)
    paper = np.median(g)
    ink = g < paper - 40
    lab, _ = nd.label(ink, np.ones((3, 3)))
    edge = list(set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0})
    keep = ink & ~np.isin(lab, edge)
    if keep.sum() < 60:
        return None
    out = np.where(np.isin(nd.grey_dilation(lab, (3, 3)), edge), paper, g) if edge else g
    x, y = np.where(keep.any(0))[0], np.where(keep.any(1))[0]
    return Image.fromarray(out[max(y[0] - 6, 0) : y[-1] + 7, max(x[0] - 8, 0) : x[-1] + 9].astype(np.uint8)).convert(
        "RGB"
    )


def forms(p, corner: str, level: bool, k: float) -> list:
    d = int(ARROW * k)
    w, h = p.size
    right = "W" in corner if level else ("S" in corner) == ("W" in corner)  # where the arrows are
    return [q for q in (p, p.crop((0, 0, w - d, h)) if right else p.crop((d, 0, w, h)), clean(p)) if q is not None]


def one(s: Sheet):
    if not s.settings["on"]:
        return None, None
    import numpy as np
    from PIL import Image

    c, q, open_ = s.get("cut")["answer"]["cuts"], s.get("corners")["answer"], s.get("type")["answer"]["open"]
    t = sides({a: v["px"] for a, v in q.items()})
    k = 0.593 if (t[2] + t[3]) / 2 < 4200 else 1.0
    at, pics = [], []
    for a in ("NW", "NE", "SE", "SW"):
        if q[a]["why"].startswith("none") or len(open_) == 1 and ("W" if open_ == ["left"] else "E") in a:
            continue  # nothing is printed on the open side
        w = c[f"window_{a}"]
        im = cut.picture(s.id, w).convert("RGB")
        x, y = q[a]["px"][0] - w["box"][0], q[a]["px"][1] - w["box"][1]
        for level in (True, False):
            for p in forms(strip(im, a, x, y, k, level), a, level, k):
                at.append((a, level))
                pics.append(np.asarray(p.resize((p.width * 2, p.height * 2), Image.LANCZOS))[..., ::-1])
    reads: dict = {}
    for key, r in zip(at, R.predict(pics, batch_size=8) if pics else []):
        reads.setdefault(key, []).append([r["rec_text"], round(float(r["rec_score"]), 3)])
    return [{"corner": a, "level": l, "km": vote(v), "reads": v} for (a, l), v in reads.items()], None
