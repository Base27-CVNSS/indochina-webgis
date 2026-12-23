"""Self-check of the cut on a small made-up scan: offline, whole pictures only, the download limit, a changed tile.
python3 work/placement/vma_place/test_cut.py"""

import io, os, sys, tempfile
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as t:
    os.environ["VMA_TILE_CACHE"] = t
    os.environ["VMA_DOWNLOAD"] = "0"
    import numpy as np
    from PIL import Image
    from vma_place import cut

    sys.path.insert(0, str(cut.REPO / "work/core"))
    from vma_core import iiif

    scan = Image.fromarray(np.random.default_rng(1).integers(0, 255, (700, 900, 3), np.uint8))
    asked = []

    def host(url, **k):  # the tile host, made up: 256 px tiles, no shrinking
        asked.append(url)
        x, y, w, h = map(int, url.split("/")[-4].split(","))
        b = io.BytesIO()
        scan.crop((x, y, x + w, y + h)).save(b, "PNG")
        return SimpleNamespace(ok=True, content=b.getvalue())

    iiif._vma_get = host
    iiif._INFO_CACHE[cut.BASE + "s"] = info = dict(width=900, height=700, tile_size=256, scale_factors=[1])
    cut.tools()
    cut.TL._info = lambda base, cache: info
    boxes = {"a": ([100, 50, 300, 300], 300), "b": ([300, 50, 500, 100], 500)}

    def fails(kind, words, f, *a):
        try:
            f(*a)
        except kind as e:
            assert words in str(e), e
        else:
            raise AssertionError(words)

    fails(cut.Waiting, "6 tiles not saved", cut.cut, "s", boxes)
    assert not asked  # 4 + 3 tiles, 1 shared: not one request
    cut.left = 5
    fails(cut.Waiting, "6 tiles not saved", cut.cut, "s", boxes)
    assert not asked  # too few allowed: nothing starts
    cut.left = 6
    got = cut.cut("s", boxes)
    assert len(asked) == 6 and cut.left == 0  # a shared tile is fetched once
    assert (np.asarray(cut.picture("s", got["a"])) == np.asarray(scan)[50:350, 100:400]).all()
    assert cut.cut("s", boxes) == got and len(asked) == 6
    fails(RuntimeError, "not the tile host", iiif._vma_get, "https://iiif.maparchive.vn/iiif/s/info.json")
    f = cut.tile_files("s", *boxes["a"])[0][1]
    keep = f.read_bytes()
    f.write_bytes(keep + b"x")
    fails(RuntimeError, "changed since the cut", cut.picture, "s", got["a"])
    f.unlink()
    fails(cut.Waiting, "1 tiles not saved any more", cut.picture, "s", got["a"])
    assert len(asked) == 6
print("test_cut.py ok: offline by default, limit kept, shared tiles once, right pixels, changed or lost tile stops")
