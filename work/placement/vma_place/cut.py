"""Module 1: which pixels do we need? Round 1 (this module) cuts around the rough corners; round 2 (strips.py) around
the found ones.

No picture is saved. A cut is a box on the scan, the width it is shown at, and a fingerprint of the saved tiles under
it;
`picture` puts it together again from those tiles. The fingerprint is of the tiles as downloaded, so it is the same
in every
Python environment. Tiles that are not saved are downloaded only with `--download N` (at most N requests, tile host
only);
otherwise the sheet waits."""

from __future__ import annotations
import hashlib, json, os, sys, threading, types
from pathlib import Path
from .paths import REPO, resolve
from .store import Sheet, Waiting

BASE = "https://iiif.maparchive.vn/iiif/"
V = TL = None
left = 0  # requests still allowed
LOCK = threading.Lock()


def tools():
    """The tile code, pointed at this repo's one tile cache, with the network shut unless the run was given a number
    of requests."""
    global V, TL, left
    if V:
        return
    os.environ.setdefault("VMA_TILE_CACHE", str(REPO / ".tile_cache/ocr"))
    sys.path.insert(0, str(REPO / "work/core"))
    try:
        import requests
    except ImportError:
        sys.modules["requests"] = types.ModuleType(
            "requests"
        )  # the reader environments have none: they only open saved tiles
    from vma_core import iiif
    from . import tiles

    get = iiif._vma_get
    left = int(os.environ.get("VMA_DOWNLOAD") or 0)

    def guarded(url, *a, **k):
        global left
        if not url.startswith("https://tiles.maparchive.vn/"):
            raise RuntimeError(f"not the tile host: {url}")
        with LOCK:
            if left <= 0:
                raise RuntimeError("no downloads left in this run")
            left -= 1
        return get(url, *a, **k)

    iiif._vma_get = guarded
    V, TL = iiif, tiles


def scan_size(sid: str) -> tuple[int, int]:
    if TL._info(BASE + sid, TL.cache_dir()) is None and left <= 0:
        raise Waiting("1 tiles not saved (the scan's size)")
    i = V.get_image_info(BASE + sid, retries=1)
    return i["width"], i["height"]


def tile_files(sid: str, box: list, width: int) -> list[tuple[str, Path]]:
    x, y, w, h = box
    urls = TL.plan([(BASE + sid, x, y, w, h, width, "default")], crop_cache=False)["tile_urls"]
    return [(u, TL.cache_dir() / f"l0_{hashlib.md5(u.encode()).hexdigest()}.jpg") for u in urls]


def fingerprint(files: list) -> str:
    h = hashlib.sha256()
    for u, p in files:
        h.update(u.encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def cut(sid: str, boxes: dict) -> dict:
    """{name: (box, width)} -> {name: {box, width, tiles}}. Waits when a tile is missing and may not be downloaded."""
    need = {k: tile_files(sid, b, w) for k, (b, w) in boxes.items()}
    missing = {u for f in need.values() for u, p in f if not p.exists()}
    if len(missing) > left:
        raise Waiting(f"{len(missing)} tiles not saved")
    for k, (b, w) in boxes.items():
        if any(u in missing for u, _ in need[k]):
            st: dict = {}
            V.fetch_crop_level0(BASE + sid, *b, w, stats=st, max_workers=6)
            if st.get("coverage") != 1:
                raise RuntimeError(f"{k}: the tile host gave only {st.get('coverage', 0):.0%} of the tiles")
    return {
        k: {"box": list(map(int, b)), "width": int(w), "tiles": fingerprint(need[k])} for k, (b, w) in boxes.items()
    }


def picture(sid: str, c: dict):
    """The picture of one cut, whole and unchanged, or an error. Works offline."""
    tools()
    f = tile_files(sid, c["box"], c["width"])
    gone = sum(not p.exists() for _, p in f)
    if gone:
        raise Waiting(f"{gone} tiles not saved any more")
    if fingerprint(f) != c["tiles"]:
        raise RuntimeError(f"the saved tiles under {c['box']} changed since the cut")
    return V.fetch_crop_level0(BASE + sid, *c["box"], c["width"])


ROUGH: dict = {}


def setup(settings: dict):
    tools()
    ROUGH.update(json.loads(Path(resolve(settings["rough"])).read_text()))


def one(s: Sheet):
    W, H = scan_size(s.id)
    q = ROUGH[s.id]["corners"]
    CFG = s.settings
    n, m, (out, inn) = CFG["window_px"], CFG["margin_px"], CFG["edge_px"]
    B = {}
    for c in ("NW", "NE", "SE", "SW"):  # full size, the rough corner in the middle
        B[f"window_{c}"] = (
            [min(max(0, round(q[c][0]) - n // 2), W - n), min(max(0, round(q[c][1]) - n // 2), H - n), n, n],
            n,
        )
    x0, x1 = max(0, int(q["NW"][0]) - m), min(W, int(q["NE"][0]) + m)
    B["margin"] = (
        [x0, 0, x1 - x0, int(min(q["NW"][1], q["NE"][1])) + 150],
        CFG["margin_width"],
    )  # above the map: sheet number, neighbours
    mid = {
        "L": (q["NW"][0] + q["SW"][0]) / 2,
        "R": (q["NE"][0] + q["SE"][0]) / 2,
        "T": (q["NW"][1] + q["NE"][1]) / 2,
        "B": (q["SW"][1] + q["SE"][1]) / 2,
    }
    for k, at in mid.items():  # the whole length of each side: the printed ticks
        a, b = (out, inn) if k in "LT" else (inn, out)
        end = W if k in "LR" else H
        p0, p1 = max(0, int(at - a)), min(end, int(at + b))
        B[f"edge_{k}"] = ([p0, 0, p1 - p0, H], p1 - p0) if k in "LR" else ([0, p0, W, p1 - p0], W)
    B = {k: v for k, v in B.items() if k.split("_")[0] in CFG["parts"]}
    return {"scan": [W, H], "rough": q, "cuts": cut(s.id, B)}, None
