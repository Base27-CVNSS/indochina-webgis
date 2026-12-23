"""Development (docs/research/fresh-run.md, 'long-line rule'): refine_corner_561.refine_one with one change. When the colour
test cannot choose a frame line (the old fallback took the line nearest the start), take the innermost candidate whose dark run
covers at least LONG of the strip; if none does, keep the old nearest choice. Text (km labels) and short margin lines are broken
or short; the map frame is the innermost long line of the border. LONG is set on physical grounds, not tuned.
The frozen refine_corner_561.py is not edited; this module rebuilds refine_one from its source with that branch replaced."""
import inspect, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import refine_corner_561 as F
import os
LONG = 0.8
MODE = os.environ.get("LONG_MODE", "innermost")   # development variants, all reported
BAND_PX = 35   # the km label row sits about 25-30 px outside the frame line (seen in the 16 Dec look)
src = inspect.getsource(F.refine_one)
old = '''            pick, why = min(cands, key=lambda i: abs(i - c0)), "nearest"'''
new = '''            pick, why = min(cands, key=lambda i: abs(i - c0)), "nearest"
            long_ = [i for i in cands if _run(dark, axis, i, a, b) >= LONG]
            if long_ and MODE == "innermost": pick, why = max(long_, key=lambda i: i * s_in), "long"
            elif long_ and MODE == "nearest": pick, why = min(long_, key=lambda i: abs(i - c0)), "long"
            elif long_ and MODE == "band":
                near = [i for i in long_ if 0 <= (i - pick) * s_in <= BAND_PX]
                if near: pick, why = max(near, key=lambda i: i * s_in), "long"'''
assert src.count(old) == 1
def _run(dark, axis, i, a, b):
    """Share of the strip where the line at position i (+-2 px) is darker than halfway from paper to ink."""
    S = dark.shape[0]; lo, hi = max(i - 2, 0), min(i + 3, S)
    strip = dark[:, a:b] if axis == "h" else dark[a:b, :]
    seg = dark[lo:hi, a:b].max(0) if axis == "h" else dark[a:b, lo:hi].max(1)
    base, ink = np.median(strip), np.percentile(strip, 99)
    return float((seg >= base + 0.5 * (ink - base)).mean()) if seg.size else 0.0
ns = dict(vars(F)); ns["_run"] = _run; ns["LONG"] = LONG; ns["MODE"] = MODE; ns["BAND_PX"] = BAND_PX
exec(compile(src.replace(old, new), F.__file__, "exec"), ns)
def refine_one(sid, c):
    ns["stored"] = F.stored; ns["WIN"] = F.WIN
    return ns["refine_one"](sid, c)
