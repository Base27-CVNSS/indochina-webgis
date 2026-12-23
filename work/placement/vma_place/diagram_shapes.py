"""The small diagram of neighbouring sheets, from its shapes alone (no text is read here).

boxes(picture)  its boxes, from the ruled lines, whatever their sizes: [{bbox, hatched, dc, dr, w_units, h_units,
                ink}]. dc, dr: columns
                and rows from the sheet's own box, which is hatched. [] when no diagram is found.
glyphs(box)     the half (W, E or none) and the raised b in one box. The number is on the top line, a small raised b
                after it for the
                western column, the half in the middle of the bottom line; a whole sheet prints its number alone."""

from __future__ import annotations
import numpy as np
from scipy import ndimage as ndi


def dark_pixels(a):
    """Pixels darker than 170 and more than 45 below the median of the 31 x 31 pixels around them. The same answer as
    with
    ndi.median_filter, but only dark pixels are looked at (0.02 s, not 2 s). Greys are sums of three channels: 510 =
    170, 135 = 45.
    An exact tie goes the way the old decimal rounding sent it."""
    s = a.astype(np.int16).sum(2)
    near = np.lib.stride_tricks.sliding_window_view(np.pad(s, 15, mode="symmetric"), (31, 31))
    n = np.arange(766)
    top = (n + 135 - (n / 3 < (n + 135) / 3 - 45)).astype(np.int16)
    out, (y, x) = np.zeros(s.shape, bool), np.nonzero(s < 510)
    for i in range(0, len(y), 4000):
        v, u = y[i : i + 4000], x[i : i + 4000]
        out[v, u] = (near[v, u] <= top[s[v, u]][:, None, None]).sum((1, 2)) <= 480
    return out


def boxes(a, L=25):
    dark = dark_pixels(a)
    h_lines = ndi.binary_opening(dark, structure=np.ones((1, L)))  # keeps long horizontal strokes only
    v_lines = ndi.binary_opening(dark, structure=np.ones((L, 1)))
    # a ruled line is broken where digits crowd it: bridge gaps along its own direction, then grow it slightly
    h_lines = ndi.binary_closing(ndi.binary_dilation(h_lines, structure=np.ones((3, 1))), structure=np.ones((1, 31)))
    v_lines = ndi.binary_closing(ndi.binary_dilation(v_lines, structure=np.ones((1, 3))), structure=np.ones((31, 1)))
    lines = ndi.binary_dilation(h_lines | v_lines, iterations=2)
    lab, n = ndi.label(lines)
    best = None
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if 90 <= ww <= 420 and 90 <= hh <= 420 and 0.5 <= ww / hh <= 2.2:
            score = (lab[sl] == i).sum()
            if best is None or score > best[0]:
                best = (score, sl, i)
    if not best:
        return []
    _, sl, i = best
    grid = lab[sl] == i
    cells, m = ndi.label(~grid)
    out = []
    for j, s2 in enumerate(ndi.find_objects(cells), 1):
        y0, y1, x0, x1 = s2[0].start, s2[0].stop, s2[1].start, s2[1].stop
        touches = y0 == 0 or x0 == 0 or y1 == grid.shape[0] or x1 == grid.shape[1]
        if touches or (x1 - x0) < 20 or (y1 - y0) < 20:
            continue
        inner = dark[sl][y0 + 3 : y1 - 3, x0 + 3 : x1 - 3]
        q = max(3, min(inner.shape) // 4)  # hatching reaches the box corners; text does not
        ink = (
            float(
                np.mean([inner[:q, :q].mean(), inner[:q, -q:].mean(), inner[-q:, :q].mean(), inner[-q:, -q:].mean()])
            )
            if inner.size
            else 0.0
        )
        out.append({"bbox": [x0 + sl[1].start, y0 + sl[0].start, x1 + sl[1].start, y1 + sl[0].start], "ink": ink})
    if len(out) < 3:
        return []
    uw = float(np.median([b["bbox"][2] - b["bbox"][0] for b in out]))
    uh = float(np.median([b["bbox"][3] - b["bbox"][1] for b in out]))
    own = max(out, key=lambda b: b["ink"])
    cx = lambda b: (b["bbox"][0] + b["bbox"][2]) / 2
    cy = lambda b: (b["bbox"][1] + b["bbox"][3]) / 2
    dx = [
        abs(cx(a) - cx(b))
        for a in out
        for b in out
        if abs(cy(a) - cy(b)) < uh / 3 and 0.7 * uw < abs(cx(a) - cx(b)) < 1.6 * uw
    ]
    dy = [
        abs(cy(a) - cy(b))
        for a in out
        for b in out
        if abs(cx(a) - cx(b)) < uw / 3 and 0.7 * uh < abs(cy(a) - cy(b)) < 1.6 * uh
    ]
    pw, ph = (float(np.median(dx)) if dx else uw), (float(np.median(dy)) if dy else uh)  # box pitch, line included
    for b in out:
        b["hatched"] = b is own
        b["w_units"] = round((b["bbox"][2] - b["bbox"][0] + pw - uw) / pw, 2)
        b["h_units"] = round((b["bbox"][3] - b["bbox"][1] + ph - uh) / ph, 2)
        b["dc"] = round((cx(b) - cx(own)) / pw, 2)
        b["dr"] = round((cy(b) - cy(own)) / ph, 2)
    return out


def _ink(c):
    g = c.mean(2) if c.ndim == 3 else c
    t = min(np.median(g) - 45, 170)
    return g < t


def glyphs(crop):
    """crop: RGB box interior. Returns dict(half, b, parts) with half in {'W','E',None} and b in {True, False}."""
    h, w = crop.shape[:2]
    m = _ink(crop)
    m[:, : max(2, w // 25)] = False
    m[:, -max(2, w // 25) :] = False  # drop the box's own ruled lines
    m[: max(2, h // 25), :] = False
    m[-max(2, h // 25) :, :] = False
    lab, n = ndi.label(m)
    comps = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        ys, xs = sl
        hh, ww = ys.stop - ys.start, xs.stop - xs.start
        area = int((lab[sl] == i).sum())
        if hh < h * 0.08 or area < 12:
            continue  # specks
        if ww > w * 0.8 or hh > h * 0.8:
            continue  # hatching blobs, frame pieces
        comps.append(dict(y0=ys.start, y1=ys.stop, x0=xs.start, x1=xs.stop, h=hh, w=ww, area=area))
    if not comps:
        return dict(half=None, b=False, ntop=0, nbot=0, lines=0)
    cy = sorted((c["y0"] + c["y1"]) / 2 for c in comps)
    if cy[-1] - cy[0] < h * 0.25:  # one line only: a whole sheet
        top, bot, lines = comps, [], 1
    else:
        cut = (cy[0] + cy[-1]) / 2
        top = [c for c in comps if (c["y0"] + c["y1"]) / 2 < cut]
        bot = [c for c in comps if (c["y0"] + c["y1"]) / 2 >= cut]
        lines = 2
    half = None
    if bot:
        x0 = min(c["x0"] for c in bot)
        x1 = max(c["x1"] for c in bot)
        y0 = min(c["y0"] for c in bot)
        y1 = max(c["y1"] for c in bot)
        bw, bh = x1 - x0, y1 - y0
        if bh > h * 0.15:
            half = "W" if bw / bh > 1.05 else "E"
    b = False
    if top:
        base = np.median([c["y1"] for c in top])
        hgt = np.median([c["h"] for c in top])
        right = max(top, key=lambda c: c["x1"])
        if right["y1"] < base - 0.3 * hgt and 0.35 * hgt <= right["h"] < 0.9 * hgt:
            b = True
    return dict(half=half, b=b, ntop=len(top), nbot=len(bot), lines=lines)
