"""Pipeline stage `tick-frame` (2nd edition): the printed grade ticks as a frame witness.

Rules: docs/research/tick-frame-check.md (S20 band check) and docs/research/tick-frame-fit.md (frame from ticks).
Run by vma-place with cwd = MAIN and the OCR venv (tiles from R2 only):
  tick_frame_stage_561.py MW/tick-frame-561/ticks.json W/grid-trial-561-refined.json W/tick-frame-561.json
1. Locate every accepted tick near where this run's sheet files put it (resumable; the heavy part).
2. Per sheet: the frame fitted from the ticks (RANSAC, tick_frame_fit.ransac) as 9 control points at the trial's
   pixels, and the S20 band verdict of the trial's own placement (pass / outside / too few ticks).
"""
import json, os, sys
from pathlib import Path
import numpy as np

os.environ.setdefault("VMA_TILES_R2", "1")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tick_frame_fit as F
import tick_band_score as B

ticks_f, trial_f, out_f = sys.argv[1:4]
trial = {s["sheet"]: s for s in json.loads(Path(trial_f).read_text())["sheets"]}
Path(ticks_f).parent.mkdir(parents=True, exist_ok=True)
F.locate(ticks_f, sorted(trial))
T = json.loads(Path(ticks_f).read_text())

rows = {}
for sid, s in trial.items():
    t = (T.get(sid) or {}).get("ticks") or []
    lt = [x["target"] for x in t if x["axis"] == "latitude"]
    lat0 = sum(lt) / len(lt) * F.G if lt else 15.0
    lo, la = F.ransac(t, "longitude", lat0), F.ransac(t, "latitude", lat0)
    r = {"name": s["name"], "ticks": len(t)}
    if "gcps" in s:
        r["s20"] = B.verdict(B.medians(s["gcps"], t))
    if lo and la:
        r["gcps"] = [{"pixel": g["pixel"], "lonlat": list(F.to_lonlat(lo[0], la[0], g["pixel"]))} for g in s.get("gcps", [])]
        r["inliers"] = {"longitude": lo[1:], "latitude": la[1:]}
    rows[sid] = r
# 0.2 (17 Dec, docs/research/tick-combined.md): where the old finder does not pass, the label finder gets a second look;
# S20 passes when either passes. TICK_LABEL_ALL=1: the label finder reads every harvested tick (tick-label-all.md).
if os.environ.get("TICK_LABEL", "1") == "1":
    import subprocess, tick_label_finder as LF
    LD = Path(out_f).parent / "tick-label-561"
    redo = sorted(i for i, r in rows.items() if r.get("s20") not in (None, "pass"))
    if redo:
        if os.environ.get("TICK_LABEL_ALL") == "1": os.environ["ALL_HARVESTED"] = "1"
        LF.cut(str(LD), redo)
        venv = Path.cwd() / "work/ocr/.venv-local-vlm/bin/python"
        subprocess.run([str(venv), str(HERE.parents[1] / "work/placement/old_runner/ocr_worker.py"), str(LD / "settings.json"),
                        str(LD / "img"), str(LD / "texts.json"), "cpu"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        LF.locate(str(LD), str(LD / "ticks.json"))
        LT = json.loads((LD / "ticks.json").read_text())
        for i in redo:
            t = (LT.get(i) or {}).get("ticks") or []
            if "gcps" in trial[i] and B.verdict(B.medians(trial[i]["gcps"], t)) == "pass":
                rows[i]["s20"] = "pass"; rows[i]["s20_by"] = "label finder"
Path(out_f).write_text(json.dumps({"rules": ["tick-frame-check.md", "tick-frame-fit.md", "tick-combined.md"], "sheets": rows}, ensure_ascii=False))
n = len(rows); tf = sum("gcps" in r for r in rows.values())
print(f"tick-frame: {n} sheets, tick frame on {tf}; S20 " + str({v: sum(r.get('s20') == v for r in rows.values()) for v in ('pass', 'outside', 'too few ticks')}))
