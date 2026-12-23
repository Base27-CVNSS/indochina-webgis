"""Module 2, the other finder: one small network reads the corner in its window (docs/research/corner-unified.md).

Five copies were trained, each without a fifth of the sheets; a sheet is answered by the copy that never saw it.
`corners` uses this
only where its setting `finder` is "network". Needs torch."""

from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from torch import nn
from . import cut
from .paths import resolve
from .shape import CORNERS
from .store import Sheet

WEIGHTS = "REPO/work/placement/models/corner-{}.pt"
FLIP = {
    "NW": (False, False),
    "NE": (True, False),
    "SE": (True, True),
    "SW": (False, True),
}  # left-right, up-down: the map to the lower right
SIZE, CUT = 600, 384  # px of a window, and of the part the network sees
SPREAD = 3.0  # px: the four readings must lie this close together
NETS: list = []
FOLD: dict = {}


class UNet(nn.Module):
    """A heat map of where the corner is."""

    def __init__(self, c=(16, 32, 64, 96, 128)):
        super().__init__()

        def block(i, o):
            two = [(i, o), (o, o)]
            return nn.Sequential(
                *(
                    m
                    for a, b in two
                    for m in (nn.Conv2d(a, b, 3, padding=1), nn.BatchNorm2d(b), nn.ReLU(inplace=True))
                )
            )

        self.d = nn.ModuleList([block(3, c[0])] + [block(c[i], c[i + 1]) for i in range(4)])
        self.u = nn.ModuleList([block(c[i + 1] + c[i], c[i]) for i in range(4)])
        self.out = nn.Conv2d(c[0], 1, 1)

    def forward(self, x):
        levels = []
        for i, b in enumerate(self.d):
            x = b(x if i == 0 else F.max_pool2d(x, 2))
            levels.append(x)
        for i in range(3, -1, -1):
            x = F.interpolate(x, size=levels[i].shape[-2:], mode="bilinear", align_corners=False)
            x = self.u[i](torch.cat([x, levels[i]], 1))
        return self.out(x)[:, 0]


def setup(settings: dict):
    cut.tools()
    for k in range(5):
        net = UNet()
        net.load_state_dict(torch.load(resolve(WEIGHTS.format(k)), map_location="cpu"))
        NETS.append(net.eval())
    FOLD.update({s: v["fold"] for s, v in json.loads(Path(resolve(settings["folds"])).read_text()).items()})


def peak(heat) -> tuple[float, float]:
    """The highest point of the heat map, refined by the 7 x 7 px around it."""
    p = 1 / (1 + np.exp(-heat))
    y, x = divmod(int(np.argmax(p)), CUT)
    y0, y1, x0, x1 = max(0, y - 3), min(CUT, y + 4), max(0, x - 3), min(CUT, x + 4)
    w = p[y0:y1, x0:x1]
    rows, columns = np.mgrid[y0:y1, x0:x1]
    return float((w * columns).sum() / w.sum()), float((w * rows).sum() / w.sum())


@torch.no_grad()
def predict(net: UNet, a, centre: tuple = (300, 300)) -> tuple[float, float, float]:
    """The mean of four readings, each with the window cut a little differently, and how far they spread."""
    out = []
    for dx, dy in ((-25, -25), (25, -25), (-25, 25), (25, 25)):
        ox, oy = (int(min(max(c + d - CUT // 2, 0), SIZE - CUT)) for c, d in zip(centre, (dx, dy)))
        part = a[oy : oy + CUT, ox : ox + CUT].astype(np.float32) / 255.0
        x, y = peak(net(torch.from_numpy(part).permute(2, 0, 1)[None])[0].numpy())
        out.append((x + ox, y + oy))
    p = np.array(out)
    m = p.mean(0)
    return float(m[0]), float(m[1]), float(np.max(np.hypot(p[:, 0] - m[0], p[:, 1] - m[1])))


def look(im, corner: str, fold: int) -> tuple[float, float, float]:
    """Where the corner is in its window, and how far its four readings spread (px)."""
    a = np.asarray(im.convert("RGB"))
    h, w = a.shape[:2]
    fx, fy = FLIP[corner]
    a = np.ascontiguousarray(a[:: -1 if fy else 1, :: -1 if fx else 1])
    x, y, spread = predict(NETS[fold], a)
    if spread > SPREAD:
        x, y, spread = predict(NETS[fold], a, centre=(x, y))  # once more, centred on the first answer
    return (w - 1 - x if fx else x), (h - 1 - y if fy else y), spread


def one(s: Sheet):
    if not s.settings["on"]:
        return None, None
    k = s.get("cut")["answer"]
    out = {}
    for c in CORNERS:
        w = k["cuts"][f"window_{c}"]
        x, y, spread = look(cut.picture(s.id, w), c, FOLD[s.id])
        why = f"network, spread {spread:.2f}" if spread <= SPREAD else f"none: network, spread {spread:.1f}"
        out[c] = {"px": [round(float(w["box"][0] + x), 2), round(float(w["box"][1] + y), 2)], "why": why}
    return out, "; ".join(f"{c} {o['why']}" for c, o in out.items() if o["why"].startswith("none")) or None
