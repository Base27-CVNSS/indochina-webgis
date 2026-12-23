"""Before module 1: roughly, where are the four corners? One network reads a small picture of the whole sheet.

    python3 -m vma_place.rough_corners OUT.json [OLD.json]      OLD: print how far the corners moved

Five copies were trained, each without a fifth of the sheets; a sheet is answered by the copy that never saw it, and
keeps that number
as its "fold". No training and no network access here. Needs torch. Rule and test:
docs/research/corner-finder-folds.md."""

from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from torch import nn
from .files import sha256
from .paths import resolve
from .shape import CORNERS

PICTURES, WEIGHTS = "W/corner-finder/img", "REPO/work/placement/models/rough-{}.pt"
SHEETS = ("REPO/work/placement/inputs/sheets-1st.json", "W/grid-cells-561.json")
FOLDS = "REPO/work/placement/inputs/rough-folds.json"  # the training split of 20 Dec 2026 (566 sheets)
W, H, STRIDE = 512, 736, 2  # px of the picture the network sees; its heat map is half that size
COPIES, BATCH = 5, 8  # few at a time: 8 GB of memory; the split (seed 20261219) is recorded in FOLDS


def layer(i: int, o: int, d: int = 1) -> nn.Sequential:
    return nn.Sequential(nn.Conv2d(i, o, 3, padding=d, dilation=d, bias=False), nn.BatchNorm2d(o), nn.ReLU(True))


class Net(nn.Module):
    """Four heat maps, one for each corner. It is told where each pixel lies on the sheet."""

    def __init__(self, c=(16, 32, 48, 64, 96)):
        super().__init__()
        self.e1 = nn.Sequential(layer(5, c[0]), layer(c[0], c[0]))
        self.e2 = nn.Sequential(nn.MaxPool2d(2), layer(c[0], c[1]), layer(c[1], c[1]))
        self.e3 = nn.Sequential(nn.MaxPool2d(2), layer(c[1], c[2]), layer(c[2], c[2]))
        self.e4 = nn.Sequential(nn.MaxPool2d(2), layer(c[2], c[3]), layer(c[3], c[3]))
        wide = [layer(c[4], c[4], d) for d in (2, 4, 8)]
        self.e5 = nn.Sequential(nn.MaxPool2d(2), layer(c[3], c[4]), *wide)
        self.d4, self.d3, self.d2 = layer(c[4] + c[3], c[3]), layer(c[3] + c[2], c[2]), layer(c[2] + c[1], c[1])
        self.out = nn.Conv2d(c[1], 4, 1)

    def forward(self, x):
        b, _, h, w = x.shape
        yy, xx = torch.meshgrid(torch.linspace(-1, 1, h), torch.linspace(-1, 1, w), indexing="ij")
        e1 = self.e1(torch.cat([x, xx.expand(b, 1, h, w), yy.expand(b, 1, h, w)], 1))
        e2 = self.e2(e1)
        e3 = self.e3(e2)
        e4 = self.e4(e3)
        d = self.e5(e4)
        for up, e in ((self.d4, e4), (self.d3, e3), (self.d2, e2)):
            d = up(torch.cat([F.interpolate(d, size=e.shape[2:], mode="bilinear", align_corners=False), e], 1))
        return self.out(d)


def peak(heat) -> tuple[float, float, float]:
    """The highest point of one heat map, refined by the 7 x 7 around it, in px of the small picture; and its
    height."""
    h, w = heat.shape
    y, x = divmod(int(heat.argmax()), w)
    y0, y1, x0, x1 = max(y - 3, 0), min(y + 4, h), max(x - 3, 0), min(x + 4, w)
    p = heat[y0:y1, x0:x1] ** 2
    rows, columns = torch.arange(y0, y1).float()[:, None], torch.arange(x0, x1).float()[None]
    px, py = float((p * columns).sum() / p.sum()), float((p * rows).sum() / p.sum())
    return (px + 0.5) * STRIDE, (py + 0.5) * STRIDE, float(heat.max())


@torch.no_grad()
def look(net: Net, sheets: list[str]) -> dict:
    """{sheet: (corners in px of the scan, height of each peak)}"""
    folder, pictures, scans = Path(resolve(PICTURES)), [], []
    for s in sheets:
        info = json.loads((folder / f"{s}.info.json").read_text())
        scans.append((info["width"] / W, info["height"] / H))
        im = Image.open(folder / f"{s}.jpg").convert("RGB")
        pictures.append(np.asarray(im.resize((W, H), Image.BILINEAR)))
    heat = torch.sigmoid(net(torch.from_numpy(np.stack(pictures)).permute(0, 3, 1, 2).float().div(255)))
    out = {}
    for s, (sx, sy), maps in zip(sheets, scans, heat):
        p = np.array([peak(m) for m in maps], dtype=np.float32)
        corners = {c: [float(p[i, 0] * sx), float(p[i, 1] * sy)] for i, c in enumerate(CORNERS)}
        out[s] = corners, [round(float(v), 3) for v in p[:, 2]]
    return out


def folds() -> dict:
    """Which copy never saw a sheet. The sheets the copies were trained on keep their recorded fold (FOLDS); a sheet
    added later was seen by no copy, and is shared out after them, list by list (1st edition, then 2nd) in order of its
    id, so any copy is fair to it. This is the rule of the trial on all 580 (docs/research/all-581-trial-2026-12-22.md)."""
    out = json.loads(Path(resolve(FOLDS)).read_text())["folds"]
    for f in SHEETS:
        new = sorted(r["sheet"] for r in json.loads(Path(resolve(f)).read_text())["rows"] if r["sheet"] not in out)
        out.update({s: i % COPIES for i, s in enumerate(new)})
    return out


def record(out_file: Path, sheets: list[str]):
    """Beside the answers: the hash of every picture, network, list and code file they were made from."""
    here = Path(__file__).resolve().parent
    pictures = [f"{PICTURES}/{s}{end}" for s in sheets for end in (".jpg", ".info.json")]
    reads = [*SHEETS, FOLDS, *(WEIGHTS.format(k) for k in range(COPIES)), *pictures]
    code = [here / n for n in ("rough_corners.py", "shape.py", "files.py", "paths.py", "profiles/series.json")]
    made_from = {
        "reads": {p: sha256(Path(resolve(p))) for p in reads},
        "code": {f.name: sha256(f) for f in code},
        "python": {"version": sys.version.split()[0], "torch": torch.__version__, "numpy": np.__version__},
    }
    out_file.with_suffix(".record.json").write_text(json.dumps(made_from, indent=1))


def main(out_file: str, old_file: str | None = None):
    torch.set_num_threads(3)
    fold, out = folds(), {}
    for k in range(COPIES):
        net = Net()
        net.load_state_dict(torch.load(resolve(WEIGHTS.format(k)), map_location="cpu"))
        net.eval()
        mine = [s for s in fold if fold[s] == k]
        for i in range(0, len(mine), BATCH):
            for s, (corners, height) in look(net, mine[i : i + BATCH]).items():
                out[s] = {"fold": k, "corners": corners, "peak": height}
        print(f"model {k}: {len(mine)} sheets", flush=True)
    record(Path(out_file), list(fold))
    Path(out_file).write_text(json.dumps(out, indent=1))
    if old_file:
        old = json.loads(Path(old_file).read_text())
        both = [s for s in out if s in old]      # sheets added after the old file have nothing to compare with
        far = sorted(
            ((math.dist(out[s]["corners"][c], old[s]["corners"][c]), s[:8], c) for s in both for c in CORNERS),
            reverse=True,
        )
        same = sum(out[s]["fold"] == old[s]["fold"] for s in both)
        print(
            f"{len(out)} sheets, {len(both)} also in the old file ({len(out) - len(both)} new); same model {same}; "
            f"corners moved over 1 px {sum(d[0] > 1 for d in far)}, ",
            end="",
        )
        print(f"over 12 px {sum(d[0] > 12 for d in far)}; largest {far[0]}")


if __name__ == "__main__":
    main(*sys.argv[1:])
