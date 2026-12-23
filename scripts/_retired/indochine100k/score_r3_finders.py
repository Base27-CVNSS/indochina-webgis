"""Round 3 score (docs/research/blind-clicks-r3.md): four finders against Tuệ's first click per window. Run once."""
import json, math, statistics, random
from pathlib import Path
T = Path("work/indochine-100k")
F = Path("~/Work/Projects/vma-fresh-run/repo/work/indochine-100k")
draw = json.loads((T / "corner-clicks-561-r3-draw.json").read_text()); ans = json.loads((T / "corner-clicks-561-r3-answers.json").read_text())
saved = json.loads((T / "corners-refined-all-561.json").read_text()); v2 = json.loads((F / "corners-refined-all-561.json").read_text())
side = json.loads((T / "corner-finder/sides/corners-side.json").read_text()); uni = json.loads((T / "corner-finder/unified/result.json").read_text())["corners"]
def get(name, sid, c):
    if name == "saved": return saved[sid][c]["px"]
    if name == "version2":
        v = v2[sid][c]; return None if str(v.get("why")).startswith("none") else v["px"]
    if name == "side": return (side.get(sid, {}).get("corners") or {}).get(c)
    return (uni.get(sid) or {}).get(c)
truth, rep = {}, {}
for w in draw["windows"]:
    a = ans[str(w["i"])]
    if a["status"] != "click": continue
    (rep if w.get("repeat") else truth)[(w["sheet"], w["corner"])] = (w["x0"] + a["x"], w["y0"] + a["y"])
noise = [math.dist(rep[k], truth[k]) for k in rep if k in truth]
sheets = sorted({k[0] for k in truth})
# a sheet is "complete" only if all four corners were clicked (unfound corners leave the sheet out of every finder alike)
full = [s for s in sheets if all((s, c) in truth for c in ("NW", "NE", "SE", "SW"))]
out = {"clicked_corners": len(truth), "unfound": 80 - len(truth), "sheets_with_4_clicks": len(full), "click_noise_px": {"n": len(noise), "median": round(statistics.median(noise), 2) if noise else None, "max": round(max(noise), 2) if noise else None}}
for name in ("saved", "version2", "side", "unified"):
    err, ans4, bad_sheets, declined = [], 0, 0, 0
    for s in full:
        got = [get(name, s, c) for c in ("NW", "NE", "SE", "SW")]
        if all(g is not None for g in got): ans4 += 1
        else: declined += sum(g is None for g in got)
        es = [math.dist(g, truth[(s, c)]) for g, c in zip(got, ("NW", "NE", "SE", "SW")) if g is not None]
        err += es
        if any(e > 12 for e in es): bad_sheets += 1
    out[name] = {"corners_answered": len(err), "within_12px": sum(e <= 12 for e in err), "over_12px": sum(e > 12 for e in err), "declined_corners": declined,
                 "sheets_all_4_answered": ans4, "sheets_with_corner_over_12px": bad_sheets, "of_sheets": len(full),
                 "median_px": round(statistics.median(err), 2), "p90_px": round(sorted(err)[int(.9 * (len(err) - 1))], 2)}
v = out["version2"]
for n in ("side", "unified"):
    o = out[n]; out[n]["PASS"] = bool(o["sheets_all_4_answered"] >= v["sheets_all_4_answered"] and o["sheets_with_corner_over_12px"] <= v["sheets_with_corner_over_12px"])
(T / "corner-clicks-561-r3-score.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
