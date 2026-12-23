"""Planted moves of one and two cells through the second-edition rule (plan: docs/research/review-r9-analyses.md, 3). Run first, in the
training environment: PYTHONPATH=scripts/indochine100k:scripts/placement work/ocr/.venv-train/bin/python scripts/indochine100k/review_r9_plants.py"""
import contextlib, io, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
# ---------- 3 two-cell plants ----------
with contextlib.redirect_stdout(io.StringIO()): import plant_test7_561 as PT
rows = {}
for lab, mult in (("one cell", 1), ("two cells", 2)):
    n = k = 0; miss = defaultdict(int)
    for sid in PT.base:
        c = PT.F3.F2.cell3.get(PT.names[sid]) or {}; g = PT.trial[sid]["gcps"]; lat = float(np.mean([p["lonlat"][1] for p in g]))
        dl = round(37.5 * mult / (.9 * 111.32 * math.cos(math.radians(lat))), 1)
        for x, d in (("longitude", dl), ("longitude", -dl), ("latitude", .5 * mult), ("latitude", -.5 * mult)):
            hit = bool(PT.F5.sig[sid]) or "pred" in c or PT.s12_planted(sid, x, d); n += 1; k += hit
            if not hit: miss[PT.names[sid]] += 1
    rows[lab] = dict(sheets=len(PT.base), plants=n, missed=n - k, sheets_with_a_miss=len(miss), missed_sheets=dict(miss))
Path("work/indochine-100k/river-check/review-r9-plants.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False)); print(json.dumps(rows, ensure_ascii=False))

