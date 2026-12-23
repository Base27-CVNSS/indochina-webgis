"""Module 3, read: the printed grade ticks along all four sides, each with its pixel.

The catalogue says which values should stand where; the mark is looked for near that place, and the frozen reader
then says
whether the label beside it prints that value. Places and side lines come from the corners this run found."""

from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from . import cut
from .paths import resolve
from .shape import GRADE, PARIS
from .store import Sheet

ENDS = {"T": ("NW", "NE"), "B": ("SW", "SE"), "L": ("NW", "SW"), "R": ("NE", "SE")}
ALONG, DARK = 180, 45  # px a tick may lie from its place; least darkness of a tick
LABEL = {"longitude": (200, 170), "latitude": (125, 280)}  # px along and outside the edge that hold a label
USUAL, WITHIN = (
    (521.0, -33.0),
    150.0,
)  # m east, north: how far the ticks lie from any right placement (the origin), and the slack
NET, BOX = None, {}


def expected(settings: dict) -> dict:
    """{sheet: its edges in grades, by the catalogue}"""
    return json.loads(Path(resolve(settings["expected"])).read_text())["sheets"]


def setup(settings: dict):
    global NET
    from . import tick_reader  # only here: the module tick_labels uses this file too, where torch is missing

    cut.tools()
    NET = tick_reader.load()
    BOX.update(expected(settings))


def side_lines(q: dict) -> dict:
    """Each side as across = m * along + c, through its two corners."""
    out = {}
    for k, (a, b) in ENDS.items():
        i = 0 if k in "TB" else 1
        m = (q[b][1 - i] - q[a][1 - i]) / (q[b][i] - q[a][i])
        out[k] = {"m": m, "c": q[a][1 - i] - m * q[a][i]}
    return out


class Side:
    """One side strip as darkness: along the side first, then from the outside of the sheet inwards."""

    def __init__(self, picture, c: dict, side: str, q: dict, box: dict):
        x, y, w, h = c["box"]
        level, first = side in "TB", side in "TL"
        d = 255.0 - np.asarray(picture(c).convert("L"), dtype=float)
        d = d.T if level else d
        self.dark = d if first else d[:, ::-1]
        start, size = (y, h) if level else (x, w)
        self.start, self.sign = (start, 1) if first else (start + size - 1, -1)  # scan px of its outer edge
        self.line, self.level = side_lines(q)[side], level
        self.ends = tuple(q[e][0 if level else 1] for e in ENDS[side])
        self.low, self.high = (box["west"], box["east"]) if level else (box["north"], box["south"])

    def place(self, value: float) -> float:
        """Where a value should stand along the side (scan px)."""
        part = (
            (value - self.low) / (self.high - self.low) if self.level else (self.low - value) / (self.low - self.high)
        )
        return self.ends[0] + part * (self.ends[1] - self.ends[0])

    def across(self, at: float) -> float:
        return self.line["m"] * at + self.line["c"]

    def rim(self, at: float) -> float:
        """The map's edge, counted from the outside of the strip."""
        return (self.across(at) - self.start) * self.sign

    def pixel(self, at: float) -> list[float]:
        p = (at, self.across(at)) if self.level else (self.across(at), at)
        return [round(float(v), 1) for v in p]


def find_tick(d, at: float, rim: float) -> int | None:
    """The darkest short stroke that runs outward from the map's edge, near its place."""
    a0, a1 = max(0, round(at) - ALONG), min(d.shape[0], round(at) + ALONG + 1)
    b0, b1 = max(0, round(rim) - 22), min(d.shape[1], round(rim) - 5)
    if a1 - a0 < 20 or b1 - b0 < 8:
        return None
    dark = d[a0:a1, b0:b1].mean(axis=1)
    peak = int(np.argmax(dark))
    return a0 + peak if dark[peak] >= DARK else None


def as_picture(d, up: int, how):
    im = Image.fromarray(np.clip(255 - d, 0, 255).astype(np.uint8)).convert("RGB")
    return im.resize((im.width * up, im.height * up), how)


def upright(d, side: str):
    """A piece of a side strip, turned so that its text reads from left to right."""
    if side in "TB":
        return d.T[::-1] if side == "B" else d.T
    return d[:, ::-1] if side == "R" else d


def label_picture(d, at: int, rim: float, side: str):
    """The label beside a tick, twice as large, or None when too little of it is on the strip."""
    along, out = LABEL["longitude" if side in "TB" else "latitude"]
    p = upright(d[max(0, at - along) : at + along, max(0, round(rim) - out) : round(rim) + 30], side)
    return as_picture(p, 2, Image.BICUBIC) if min(p.shape) >= 40 else None


def look(picture, cuts: dict, q: dict, box: dict, cfg: dict) -> list[dict]:
    """picture(cut) -> image. q: corners. box: the sheet's edges in grades (west, east, north, south)."""
    from .tick_reader import prints

    out = []
    for axis, sides, lo, hi in (("longitude", "TB", "west", "east"), ("latitude", "LR", "south", "north")):
        lo, hi, step = box[lo], box[hi], cfg["step"]
        values = [round(n * step, 3) for n in range(math.ceil(lo / step), math.floor(hi / step) + 1)]
        values = [v for v in values if cfg["inset"] <= (v - lo) / (hi - lo) <= 1 - cfg["inset"]]
        for side in sides:
            S = Side(picture, cuts[f"edge_{side}"], side, q, box)
            for v in values:
                r = {"side": side, "axis": axis, "value": v, "tick": None, "accepted": None}
                out.append(r)
                near = S.place(v)
                at = find_tick(S.dark, near, S.rim(near))
                if at is None:
                    continue
                r["tick"] = S.pixel(at)
                im = label_picture(S.dark, at, S.rim(at), side)
                if im is not None:
                    r["accepted"] = prints(NET, im, axis, v, cfg["tau"], cfg["gate"])
    return out


# --- do the ticks lie where a placement puts them? ---
def offset(gcps: list, ticks: list) -> tuple:
    """Median distance (m east, m north) from each tick's place under this placement to the value it prints; None:
    under two ticks."""
    X = np.array([[g["pixel"][0], g["pixel"][1], 1] for g in gcps])
    fit = np.linalg.lstsq(X, np.array([g["lonlat"] for g in gcps]), rcond=None)[0]
    east, north = [], []
    for t in ticks:
        lon, lat = np.array([*t["pixel"], 1]) @ fit
        if t["axis"] == "longitude":
            east.append(((lon - PARIS) / GRADE - t["target"]) * GRADE * 111320 * math.cos(math.radians(lat)))
        else:
            north.append((lat / GRADE - t["target"]) * GRADE * 110540)
    return tuple(float(np.median(v)) if len(v) >= 2 else None for v in (east, north))


def verdict(gcps: list, ticks: list) -> str:
    """pass, outside, or too few ticks."""
    off = offset(gcps, ticks)
    if None in off:
        return "too few ticks"
    return "pass" if all(abs(a - b) <= WITHIN for a, b in zip(off, USUAL)) else "outside"


def one(s: Sheet):
    k = s.get("cut")["answer"]["cuts"]
    q = {c: v["px"] for c, v in s.get("corners")["answer"].items()}
    return look(lambda c: cut.picture(s.id, c), k, q, BOX[s.id], s.settings), None
