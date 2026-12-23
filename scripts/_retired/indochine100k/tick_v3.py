"""v3: flatten the paper and deepen faint ink before anything else, so faint type is located whole.

tick_locate takes ink as gray < 140. Some plates print a light thin face at about 150-190, so its glyphs break
into fragments (`115G10'` found as `10`) or vanish. enhance() divides out the local paper tone (median over a
wide window) and scales the ink depth by GAIN, so a faint stroke 50 levels below its paper lands under 140 and
noise 15 levels below stays well above it. Weights, chains and scoring are v2's; only the pixels change.
"""
import numpy as np
from PIL import Image

GAIN, WIN = 2.0, 121


def median(a, size):
    """scipy's ndi.median_filter(a, size), value for value, by counting grey by grey: about 4 times faster on a window this wide."""
    k = size // 2; p = np.pad(a, ((k, size - 1 - k),) * 2, mode="symmetric"); c = np.zeros((p.shape[0] + 1, p.shape[1] + 1), np.int32)
    out, left = np.empty(a.shape, a.dtype), np.ones(a.shape, bool)
    for v in np.unique(p):
        np.cumsum(np.cumsum(p <= v, 0, dtype=np.int32), 1, out=c[1:, 1:])
        hit = left & (c[size:, size:] - c[:-size, size:] - c[size:, :-size] + c[:-size, :-size] > size * size // 2)
        out[hit] = v; left &= ~hit
        if not left.any(): break
    return out


def enhance(g):
    g = g.astype(np.float32)
    small = median(g[::4, ::4], size=max(3, WIN // 4))  # paper tone, at 1/4 scale for speed
    bg = np.kron(small, np.ones((4, 4), np.float32))[:g.shape[0], :g.shape[1]]
    depth = np.clip(bg - g, 0, None)
    return np.clip(255 - GAIN * depth, 0, 255).astype(np.uint8)


def enhance_im(im):
    return Image.fromarray(enhance(np.array(im.convert("L"))))


def read_lex_v3(im, axis, net):
    from tick_score_v2 import read_lex_v2
    return read_lex_v2(enhance_im(im), axis, net)
