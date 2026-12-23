"""Where do the printed coordinate ticks sit, and which placement puts them at their printed value?

For each sheet given, find every interior graticule tick the way harvest_all_ticks.py does (snap to the
tick mark near where the record box and saved corners expect it), but keep the tick's pixel position.
Only ticks whose label the tick reader (v3) accepted are kept, so each one is "grade X is printed here".
Then for each placement (routing.json of two runs) fit an affine pixel -> lon/lat from its control points
and report how far, in metres, each tick lands from its printed value.

Run from the main checkout with the OCR venv:
  VMA_TILES_R2=1 work/ocr/.venv/bin/python <worktree>/scripts/indochine100k/tick_position_check.py OUT.json RUN_A RUN_B id [id ...]
Reads tiles from R2 (never the Worker host). No reading, no Gemini, no writes except OUT.json.
"""
import json, math, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ARGS = sys.argv[1:] if __name__ == "__main__" else []
sys.argv = [sys.argv[0]]
src = (HERE / "harvest_all_ticks.py").read_text().replace("\nmain()\n", "\n")
H = {"__file__": str(HERE / "harvest_all_ticks.py"), "__name__": "harvest"}
exec(compile(src, "harvest_all_ticks.py", "exec"), H)
ig = H["ig"]

import os
ACC = json.loads(Path(os.environ.get("TICK_ACC", "work/indochine-100k/tick-v3-all/accepts.json")).read_text())
ok = {(v["map_id"], v["axis"], v["target"]) for v in ACC.values() if v["accepted"]}


def placements(run):
    p = {}
    for ed in ("2nd",):
        f = Path(run) / f"indochine-100k-{ed}" / "routing.json"
        for name, v in json.loads(f.read_text())["placed"].items():
            if "gcps" in v: p[v["sheet"]] = v["gcps"]
    return p




def affine(gcps):
    P = np.array([[g["pixel"][0], g["pixel"][1], 1.0] for g in gcps])
    L = np.array([g["lonlat"] for g in gcps])
    return np.linalg.lstsq(P, L, rcond=None)[0]


def err_m(A, px, axis, target):
    lon, lat = np.array([px[0], px[1], 1.0]) @ A
    if axis == "longitude":
        return ((lon - ig.PARIS) / ig.GRADE - target) * ig.GRADE * 111320 * math.cos(math.radians(lat))
    return (lat / ig.GRADE - target) * ig.GRADE * 110540


CACHE = {}


def ticks_of(mid):
    if not CACHE: CACHE.update(records=ig.catalogue(), rows={r["id"]: r for r in ig.rows()})
    records, rows = CACHE["records"], CACHE["rows"]
    row, saved = rows[mid], json.loads((ig.WORK / f"{mid}.json").read_text())
    box, err = ig.record_box(row, records)
    base = row["iiif_image"] or f"https://iiif.maparchive.vn/iiif/{mid}"
    info = ig.T.get_image_info(base); W, Hh = info["width"], info["height"]
    rough = H["rough_frame"](base, W, Hh, saved)
    corners, lines = saved["corners"], saved["lines"]
    west_g, east_g = [(box[k] - ig.PARIS) / ig.GRADE for k in ("west", "east")]
    north_g, south_g = [box[k] / ig.GRADE for k in ("north", "south")]
    found = []
    for axis, sides in (("longitude", "TB"), ("latitude", "LR")):
        values = H["ticks"](west_g, east_g) if axis == "longitude" else H["ticks"](south_g, north_g)
        for side in sides:
            d, origin, step, a0 = ig.frame_strip(base, side, rough, W, Hh, full_along=True)
            start, end = (("NW", "NE") if side == "T" else ("SW", "SE") if side == "B"
                          else ("NW", "SW") if side == "L" else ("NE", "SE"))
            for target in values:
                if (mid, axis, target) not in ok: continue
                frac = ((target - west_g) / (east_g - west_g) if axis == "longitude"
                        else (north_g - target) / (north_g - south_g))
                c = 0 if axis == "longitude" else 1
                approx = corners[start][c] + frac * (corners[end][c] - corners[start][c])
                rim = lines[side]["m"] * approx + lines[side]["c"]
                tick = ig.locate_tick(d, approx - a0, (rim - origin) * step)
                if tick is None: continue
                pos = a0 + tick
                across = lines[side]["m"] * pos + lines[side]["c"]
                px = (pos, across) if axis == "longitude" else (across, pos)
                # R1 corner zone: within 1% of the side length from either end of the side
                e0, e1 = sorted((corners[start][c], corners[end][c]))
                r1 = min(pos - e0, e1 - pos) < 0.01 * (e1 - e0)
                # R2 ratio test, on the same window and band locate_tick scores
                along, rim_x = approx - a0, (rim - origin) * step
                lo, hi = max(0, round(along) - 180), min(d.shape[0], round(along) + 181)
                cl, ch = max(0, round(rim_x) - 22), min(d.shape[1], round(rim_x) - 5)
                sc = d[lo:hi, cl:ch].mean(axis=1); pk = tick - lo
                far = np.abs(np.arange(len(sc)) - pk) > 10
                second = float(sc[far].max()) if far.any() else 0.0
                r2 = second >= 0.8 * float(sc[pk])
                found.append({"side": side, "axis": axis, "target": target, "pixel": [round(px[0], 1), round(px[1], 1)],
                              "r1_corner": bool(r1), "r2_ambiguous": bool(r2), "ratio": round(second / float(sc[pk]), 3)})
    return found


if __name__ == "__main__":
    out_path, run_a, run_b, ids = ARGS[0], ARGS[1], ARGS[2], ARGS[3:]
    PA, PB = placements(run_a), placements(run_b)
    res = {}
    for mid in ids:
        try:
            t = ticks_of(mid)
        except Exception as e:
            res[mid] = {"error": f"{type(e).__name__}: {e}"}; print(mid, "error", e, flush=True); continue
        r = {"ticks": t}
        for tag, P in (("a", PA), ("b", PB)):
            if mid in P:
                A = affine(P[mid])
                e = [err_m(A, x["pixel"], x["axis"], x["target"]) for x in t]
                r[tag] = {"median_abs_m": round(float(np.median(np.abs(e))), 1) if e else None,
                          "max_abs_m": round(float(np.max(np.abs(e))), 1) if e else None, "n": len(e)}
        res[mid] = r
        print(mid, len(t), r.get("a"), r.get("b"), flush=True)
    Path(out_path).write_text(json.dumps(res, indent=1))
    print("hosts", dict(H["HOSTS"]))
