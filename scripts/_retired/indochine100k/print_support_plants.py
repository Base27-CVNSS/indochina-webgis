"""Planted wrong cells under "print must support the cell" (rule: docs/research/print-support-561.md). Training environment:
PYTHONPATH=scripts/indochine100k:scripts/placement work/ocr/.venv-train/bin/python scripts/indochine100k/print_support_plants.py"""
import contextlib, io, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import plant_test7_561 as PT
some = lambda sid, ax, d: any(PT.acc(cs, round(v + d, 1)) for v, cs in PT.byax.get((sid, ax), []))
res = {}
for lab, mult in (("one cell", 1), ("two cells", 2)):
    n = old = new = 0; miss = defaultdict(list)
    for sid in PT.base:
        c = PT.F3.F2.cell3.get(PT.names[sid]) or {}; lat = float(np.mean([p["lonlat"][1] for p in PT.trial[sid]["gcps"]]))
        dl = round(37.5 * mult / (.9 * 111.32 * math.cos(math.radians(lat))), 1)
        for x, d in (("longitude", dl), ("longitude", -dl), ("latitude", .5 * mult), ("latitude", -.5 * mult)):
            o = "latitude" if x == "longitude" else "longitude"; n += 1
            stop = bool(PT.F5.sig[sid]) or "pred" in c or PT.s12_planted(sid, x, d)      # a planted cell contradicts any diagram reading
            through = not stop and some(sid, x, d) and some(sid, o, 0.)
            old += not stop; new += through
            if through: miss[PT.names[sid]].append(f"{x} {d:+}")
    res[lab] = dict(sheets=len(PT.base), plants=n, missed_before=old, missed_now=new, sheets_now=dict(miss))
Path("work/indochine-100k/print-support-plants.json").write_text(json.dumps(res, indent=1, ensure_ascii=False)); print(json.dumps(res, ensure_ascii=False))
