"""The small network that reads a grade label (114g70) printed beside a tick. Frozen; needs torch.

A label is found first: glyph-sized dark blobs, chained left to right. A label printed on two lines (20g over 40') is
joined
into one. The network then gives a probability to every label the series can print, so a reading is a comparison
between
legal labels and never a free guess. How it was trained and tested: docs/paper-ticks/draft.md."""

from __future__ import annotations
from typing import NamedTuple
import numpy as np
import torch
from PIL import Image
from scipy import ndimage
from torch import nn
from .paths import resolve

WEIGHTS = "REPO/work/placement/models/grade-label.pt"
H, W = 32, 192  # px of the picture of one label
VOCAB = "0123456789g"  # 0 is the blank sign of the network
WHOLE = {"longitude": (3, 100, 130), "latitude": (2, 10, 27)}  # digits, lowest and highest whole grade
FULL_ALONG = {"longitude": (540, 800), "latitude": (500,)}  # size of a crop along the edge when nothing is cut off
GAIN, WINDOW = 2.0, 121  # how much the ink is deepened; px over which the paper's tone is taken

_ctc = nn.functional.ctc_loss


# --- find the label ---
def median(a, size: int):
    """scipy's median_filter(a, size), value for value, by counting grey by grey: about 4 times faster on so wide a
    window."""
    k = size // 2
    p = np.pad(a, ((k, size - 1 - k),) * 2, mode="symmetric")
    c = np.zeros((p.shape[0] + 1, p.shape[1] + 1), np.int32)
    out, left = np.empty(a.shape, a.dtype), np.ones(a.shape, bool)
    for v in np.unique(p):
        np.cumsum(np.cumsum(p <= v, 0, dtype=np.int32), 1, out=c[1:, 1:])
        count = c[size:, size:] - c[:-size, size:] - c[size:, :-size] + c[:-size, :-size]
        hit = left & (count > size * size // 2)
        out[hit] = v
        left &= ~hit
        if not left.any():
            break
    return out


def enhance(grey):
    """Flatten the paper and deepen faint ink, so that a light, thin label is found whole."""
    g = grey.astype(np.float32)
    small = median(g[::4, ::4], size=max(3, WINDOW // 4))  # the paper's tone, at a quarter of the size for speed
    paper = np.kron(small, np.ones((4, 4), np.float32))[: g.shape[0], : g.shape[1]]
    return np.clip(255 - GAIN * np.clip(paper - g, 0, None), 0, 255).astype(np.uint8)


def blobs(g, max_w: int = 60) -> list:
    """Dark blobs the size of a glyph: [(x, y, width, height)]."""
    lab, _ = ndimage.label(g < 140, structure=np.ones((3, 3)))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if 12 <= h <= 60 and w <= max_w and (lab[sl] == i).sum() >= 15:
            out.append((sl[1].start, sl[0].start, w, h))
    return out


def chains(g) -> list:
    """Rows of three blobs or more, longest first."""
    bl, found = blobs(g), []
    for x, y, w, h in bl:
        cy = y + h / 2
        row = sorted(b for b in bl if abs(b[1] + b[3] / 2 - cy) < h * 0.9)
        cur = [row[0]]
        for b in row[1:]:
            if b[0] - (cur[-1][0] + cur[-1][2]) < 2.0 * b[3]:
                cur.append(b)
            else:
                found.append(cur)
                cur = [b]
        found.append(cur)
    unique = {tuple(c): c for c in found if len(c) >= 3}
    return sorted(unique.values(), key=len, reverse=True)


def split_chain(chain: list) -> list:
    """Cut a chain at a gap wider than a glyph is high: the label, and 'E. Paris' beside it."""
    h = float(np.median([b[3] for b in chain]))
    out, cur = [], [chain[0]]
    for b in chain[1:]:
        if b[0] - (cur[-1][0] + cur[-1][2]) > h:
            out.append(cur)
            cur = []
        cur.append(b)
    out.append(cur)
    return out


def label_chains(g) -> list:
    """Every chain that could be a label."""
    return [p for c in chains(g) for p in split_chain(c) if 3 <= len(p) <= 12]


def box(chain: list) -> tuple:
    return (
        min(b[0] for b in chain),
        min(b[1] for b in chain),
        max(b[0] + b[2] for b in chain),
        max(b[1] + b[3] for b in chain),
    )


def second_line(chain: list, g) -> tuple | None:
    """Box of the ink just under a label, or None. Digits that touch make wide blobs, so blobs up to 120 px count
    here."""
    x0, y0, x1, y1 = box(chain)
    h = y1 - y0
    under = [
        b for b in blobs(g, 120) if y1 - h * 0.2 < b[1] < y1 + 2.0 * h and b[0] < x1 + h and b[0] + b[2] > x0 - h
    ]
    return box(under) if len(under) >= 2 or any(b[3] >= 0.6 * h for b in under) else None


def likeness(chain: list, g, axis: str) -> float:
    """How little a chain looks like the label of the tick in the middle of the crop; low is good.
    Glyphs of one height, a raised g, the usual length, near the middle."""
    heights = np.array([b[3] for b in chain], float)
    middle = np.array([b[1] + b[3] / 2 for b in chain], float)
    med = float(np.median(heights))
    uneven = float(heights[heights >= 0.7 * med].std() / med)
    raised = bool(np.any((middle < np.median(middle) - 0.2 * med) & (heights < 0.95 * heights.max())))
    x0, y0, x1, y1 = box(chain)
    along, extent = ((x0 + x1) / 2, g.shape[1]) if axis == "longitude" else ((y0 + y1) / 2, g.shape[0])
    s = 3.0 * uneven + 0.15 * abs(len(chain) - (WHOLE[axis][0] + 3))
    s += -1.5 if raised else 0.0
    s += 6.0 * (abs(along - extent / 2) / extent) if extent in FULL_ALONG[axis] else 0.0
    return s


# --- read it ---
class Net(nn.Module):
    """A small convolutional and recurrent reader."""

    def __init__(self):
        super().__init__()

        def block(i, o):
            return [nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU()]

        self.cnn = nn.Sequential(
            *block(1, 32),
            nn.MaxPool2d(2),
            *block(32, 64),
            nn.MaxPool2d(2),
            *block(64, 128),
            *block(128, 128),
            nn.MaxPool2d((2, 1)),
        )
        self.proj = nn.Linear(128 * (H // 8), 128)
        self.rnn = nn.GRU(128, 96, bidirectional=True, batch_first=True)
        self.out = nn.Linear(192, len(VOCAB) + 1)

    def forward(self, x):  # (picture, 1, H, W) -> (time, picture, sign) log probabilities, time = W / 4
        f = self.cnn(x)
        b, c, h, w = f.shape
        f, _ = self.rnn(self.proj(f.permute(0, 3, 1, 2).reshape(b, w, c * h)))
        return self.out(f).log_softmax(-1).permute(1, 0, 2)


def load() -> Net:
    net = Net()
    net.load_state_dict(torch.load(resolve(WEIGHTS), map_location="cpu"))
    return net.eval()


def codes(text: str) -> list[int]:
    return [VOCAB.index(c) + 1 for c in text]


class Lexicon(NamedTuple):
    """Every label the series can print on one axis: each tenth of a grade, and each whole grade without its 00."""

    values: list
    full: list  # places of the labels with minutes (114g70); a bare whole grade (114g) is only ever a rival
    signs: torch.Tensor
    lengths: torch.Tensor


def lexicon(axis: str) -> Lexicon:
    _, lo, hi = WHOLE[axis]
    values, full, texts = [], [], []
    for t in range(lo * 10, hi * 10 + 10):
        v = t / 10
        whole = int(v + 1e-6)
        full.append(len(texts))
        values.append(v)
        texts.append(f"{whole}g{int(round((v - whole) * 100)):02d}")
        if t % 10 == 0:
            values.append(v)
            texts.append(f"{whole}g")
    signs = torch.tensor([n for t in texts for n in codes(t)], dtype=torch.long)
    return Lexicon(values, full, signs, torch.tensor([len(t) for t in texts], dtype=torch.long))


LEXICON = {axis: lexicon(axis) for axis in WHOLE}


def fit(a):
    """At most W wide, filled with white to exactly W."""
    if a.shape[1] > W:
        a = np.array(Image.fromarray(a).resize((W, H), Image.BILINEAR))
    return np.pad(a, ((0, 0), (0, W - a.shape[1])), constant_values=255)


def one_line(g, chain: list):
    """The label as one line of text, H high: its first line, then its second."""
    first = box(chain)
    p = max(4, int((first[3] - first[1]) * 0.3))
    out = []
    for b in (first, second_line(chain, g)):
        if b is None:
            continue
        im = Image.fromarray(g[max(0, b[1] - p) : b[3] + p, max(0, b[0] - p) : b[2] + p])
        out.append(np.array(im.resize((max(1, round(im.width * H / im.height)), H), Image.BILINEAR)))
        out.append(np.full((H, 6), 255, np.uint8))
    return fit(np.concatenate(out[:-1], axis=1))


def greedy(logp) -> str:
    """What the network would read if any text were allowed."""
    text, last = [], 0
    for i in logp.exp().max(-1)[1].tolist():
        if i != last and i != 0:
            text.append(VOCAB[i - 1])
        last = i
    return "".join(text)


@torch.no_grad()
def score(net: Net, g, chain: list, lex: Lexicon) -> tuple:
    """Log probability of every legal label in this chain; the free reading, and its log probability."""
    ink = torch.from_numpy((255 - one_line(g, chain)).astype(np.float32) / 255.0)[None]
    lp = net(ink[None])[:, 0]
    time, n = lp.shape[0], len(lex.values)
    legal = -_ctc(
        lp[:, None, :].expand(time, n, lp.shape[1]),
        lex.signs,
        torch.full((n,), time, dtype=torch.long),
        lex.lengths,
        blank=0,
        reduction="none",
    )
    free = greedy(lp)
    target = torch.tensor(codes(free), dtype=torch.long)[None]
    lf = -_ctc(lp[:, None, :], target, torch.tensor([time]), torch.tensor([len(free)]), blank=0, reduction="none")
    return legal, free, lf[0].item()


def prints(net: Net, im, axis: str, value: float, tau: float, gate: float) -> bool:
    """Does the label in this crop print this value? It must beat every other legal label by tau, and come within
    gate of the network's free reading."""
    g, lex = enhance(np.array(im.convert("L"))), LEXICON[axis]
    own = [i for i in lex.full if abs(lex.values[i] - value) < 1e-6]
    if not own:
        return False
    for chain in sorted(label_chains(g), key=lambda c: likeness(c, g, axis))[:3]:
        legal, _, free = score(net, g, chain, lex)
        legal, free = torch.tensor([round(x, 3) for x in legal.tolist()]), round(free, 3)
        mine = legal[own[0]].item()
        legal[own] = float("-inf")
        if mine - legal.max().item() >= tau and mine - free >= gate:
            return True
    return False


def labels(net: Net, grey, axis: str, x: int, y: int, tau: float, gate: float) -> list[dict] | None:
    """Every label in a strip, with no expected value: [{value, x, y, margin}]. x, y: the strip's corner on the
    scan."""
    if grey.min() == 255:
        return None
    g, lex, seen, out = enhance(grey), LEXICON[axis], set(), []
    for chain in label_chains(g):
        if tuple(chain) in seen:
            continue
        seen.add(tuple(chain))
        legal, text, free = score(net, g, chain, lex)
        best = max(lex.full, key=lambda i: float(legal[i]))
        rivals = legal.clone()
        rivals[best] = -1e9
        margin = float(legal[best] - rivals.max())
        if margin < tau or float(legal[best]) - (free if text else 0.0) < gate:
            continue
        x0, y0, x1, y1 = box(chain)
        out.append(
            {"value": lex.values[best], "x": x + (x0 + x1) / 2, "y": y + (y0 + y1) / 2, "margin": round(margin, 1)}
        )
    return out
