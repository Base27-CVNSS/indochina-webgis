"""Test B of docs/research/print-checks-2026-12-21.md: as placed, and with the placement moved 1 km east, west, north, south.
    VMA_MAIN=... PYTHONPATH=work/placement python3 work/placement/score/line_check.py 1|2        the half of the sheets: 1 to settle, 2 to score"""
import csv, hashlib, json, sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from vma_place import cut, line_check as LC
from vma_place.paths import REPO

RUN = REPO / "work/placement/runs/modules-2026-12-21-f"; B = [RUN / "second-look", RUN / "results", Path((RUN / "under.txt").read_text().strip())]; rd = lambda p: json.loads(Path(p).read_text())
own = lambda ed, m, i: rd(next(p for b in B if (p := b / ed / m / f"{i}.json").exists()))["answer"]
NAME = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]; half = lambda i: 1 + int(hashlib.md5(i.encode()).hexdigest(), 16) % 2
SEEN = {i for f in ("controls.json", "controls2.json") if (p := REPO / "work/placement/answers/degree-lines" / f).exists() for i in rd(p)} | {"d60287ef-6904-49ab-8ec6-e24a648d25cb"}
MOVES = {"as placed": (0, 0), "east": (1, 0), "west": (-1, 0), "north": (0, 1), "south": (0, -1)}


def one(r):
    i, ed = r["sheet"], r["edition"]; cut.tools(); w, h = cut.scan_size(i); width = round(w / LC.SCAN)
    if any(not q.exists() for _, q in cut.tile_files(i, [0, 0, w, h], width)): return r, None
    im = cut.picture(i, cut.cut(i, {"m": ([0, 0, w, h], width)})["m"]).convert("RGB"); g, full = np.asarray(im).min(2).astype(float), w / im.size[0]
    q = {c: np.array(v["px"]) / full for c, v in own(ed, "corners", i).items()}; f = own(ed, "verdict", i)["frame"]
    return r, {k: LC.judge(g, q, f, m) for k, m in MOVES.items()}


if __name__ == "__main__":
    want = int(sys.argv[1]); rows = [r for r in csv.DictReader((RUN / "sheets.tsv").open(), delimiter="\t") if r["decision"] == "placed" and r["edge_checked"] != "single" and half(r["sheet"]) == want and r["sheet"] not in SEEN]
    with Pool(4) as p: R = list(p.imap_unordered(one, rows, chunksize=4))
    T = Counter(); told = Counter(); json.dump([[r["sheet"], v] for r, v in R], open(sys.argv[2], "w")) if len(sys.argv) > 2 else None
    for r, v in R:
        if not v: T["scan not saved", r["edge_checked"]] += 1; continue
        T["as placed", r["edge_checked"], v["as placed"]["says"]] += 1
        for k in list(MOVES)[1:]: told["moved 1 km", "unmoved: " + v["as placed"]["says"], v[k]["says"]] += 1
        if v["as placed"]["says"] == "objects": print("OBJECTS", NAME[r["sheet"]], r["edition"], r["edge_checked"], v["as placed"]["sure"])
    print(len(R), "sheets"); [print("  ", *k, n) for k, n in sorted(T.items())]; [print("  ", *k, n) for k, n in sorted(told.items())]
