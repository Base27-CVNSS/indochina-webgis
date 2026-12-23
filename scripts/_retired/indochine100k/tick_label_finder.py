"""Tick finder from the grade label (rule: docs/research/tick-label-finder.md).

  cut:    VMA_TILES_R2=1 <ocr venv python> tick_label_finder.py cut DIR id [id ...]     (cwd = checkout with the sheet files)
          -> DIR/img/<id>_<side>_<axis>_<value>.png and DIR/meta.json (where each crop sits on its side)
  read:   python3.13 work/placement/old_runner/ocr_worker.py DIR/settings.json DIR/img DIR/texts.json cpu
  locate: python3 tick_label_finder.py locate DIR OUT.json   -> {id: {"ticks": [...]}} like tick_position_check
"""
import json, os, re, sys
from pathlib import Path
import numpy as np

ALONG, OUT_PX, IN_PX, SNAP, UP = 300, 200, 10, 30, 2


def cut(d_out, ids):
    sys.argv = [sys.argv[0]]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import tick_position_check as C
    from PIL import Image
    ig, H = C.ig, C.H
    D = Path(d_out); (D / "img").mkdir(parents=True, exist_ok=True)
    meta = json.loads((D / "meta.json").read_text()) if (D / "meta.json").exists() else {}
    (D / "settings.json").write_text(json.dumps({"det": "PP-OCRv5_mobile_det", "rec": "PP-OCRv5_mobile_rec",
                                                 "upscale": UP, "rotations": [0], "boxes": True}))
    records = ig.catalogue(); rows = {r["id"]: r for r in ig.rows()}
    for mid in ids:
        if any(k.startswith(mid) for k in meta): continue
        row, saved = rows[mid], json.loads((ig.WORK / f"{mid}.json").read_text())
        box, err = ig.record_box(row, records)
        base = row["iiif_image"] or f"https://iiif.maparchive.vn/iiif/{mid}"
        info = ig.T.get_image_info(base); W, Hh = info["width"], info["height"]
        rough = H["rough_frame"](base, W, Hh, saved)
        corners, lines = saved["corners"], saved["lines"]
        west_g, east_g = [(box[k] - ig.PARIS) / ig.GRADE for k in ("west", "east")]
        north_g, south_g = [box[k] / ig.GRADE for k in ("north", "south")]
        for axis, sides in (("longitude", "TB"), ("latitude", "LR")):
            values = H["ticks"](west_g, east_g) if axis == "longitude" else H["ticks"](south_g, north_g)
            for side in sides:
                d, origin, step, a0 = ig.frame_strip(base, side, rough, W, Hh, full_along=True)
                start, end = (("NW", "NE") if side == "T" else ("SW", "SE") if side == "B"
                              else ("NW", "SW") if side == "L" else ("NE", "SE"))
                for target in values:
                    pool = C.ok if not os.environ.get("ALL_HARVESTED") else {(v["map_id"], v["axis"], v["target"]) for v in C.ACC.values()}
                    if (mid, axis, target) not in pool: continue
                    frac = ((target - west_g) / (east_g - west_g) if axis == "longitude"
                            else (north_g - target) / (north_g - south_g))
                    c = 0 if axis == "longitude" else 1
                    approx = corners[start][c] + frac * (corners[end][c] - corners[start][c])
                    rim = lines[side]["m"] * approx + lines[side]["c"]
                    along, rim_x = approx - a0, (rim - origin) * step
                    p0, p1 = max(0, round(along) - ALONG), min(d.shape[0], round(along) + ALONG)
                    out_px = OUT_PX if axis == "longitude" else OUT_PX + 110
                    q0, q1 = max(0, round(rim_x) - out_px), min(d.shape[1], round(rim_x) + IN_PX)
                    patch = d[p0:p1, q0:q1]
                    if axis == "longitude":
                        patch = patch.T
                        if side == "B": patch = patch[::-1]
                    elif side == "R": patch = patch[:, ::-1]
                    if min(patch.shape) < 40: continue
                    name = f"{mid}_{side}_{axis}_{target}.png"
                    Image.fromarray(np.clip(255 - patch, 0, 255).astype(np.uint8)).save(D / "img" / name)
                    band = d[p0:p1, max(0, round(rim_x) - 22):max(1, round(rim_x) - 5)].mean(axis=1)
                    meta[name] = {"id": mid, "side": side, "axis": axis, "target": target, "a0": a0, "p0": p0,
                                  "band": [round(float(v), 1) for v in band],
                                  "rim_line": lines[side], "approx": approx}
        (D / "meta.json").write_text(json.dumps(meta))
        print(mid, "cut", flush=True)


def match(t, axis, target):
    """Along-position (in patch pixels, before upscale) of the label for `target`, or None."""
    ip, dp = str(int(target)), f"{round((target % 1) * 100):02d}"
    L = [(s, b) for s, b in zip(t["lines"], t["boxes"])]
    if axis == "longitude":
        for s, b in L:                                           # one box: 115G40' (G may read as 6, 9, C, °, ,)
            m = re.search(rf"{ip}\D?.?\D?{dp}", s)
            if m:                                                # the separator: just before the decimal part
                k = m.end() - len(dp)
                return (b[0] + (b[2] - b[0]) * k / max(1, len(s))) / UP
        for s, b in L:                                           # two boxes side by side
            if re.search(rf"{ip}\D?.?$", s.replace(" ", "")):
                for s2, b2 in L:
                    if b2 is not b and re.match(rf"^\D?{dp}", s2.replace(" ", "")) and 0 <= b2[0] - b[2] < 40 * UP \
                            and abs((b2[1] + b2[3]) - (b[1] + b[3])) < 30 * UP:
                        return (b[2] + b2[0]) / 2 / UP
        return None
    for s, b in L:                                               # latitude: integer box above the decimal box
        if re.match(rf"^\D?{ip}", s.replace(" ", "")):
            for s2, b2 in L:
                if b2 is not b and re.match(rf"^\D?{dp}", s2.replace(" ", "")) and -15 * UP <= b2[1] - b[3] < 30 * UP \
                        and abs((b2[0] + b2[2]) - (b[0] + b[2])) < 60 * UP:
                    return (b[3] + b2[1]) / 2 / UP
    for s, b in L:                                               # or both on one line
        if re.search(rf"^\D?{ip}\D?.?\D?{dp}", s.replace(" ", "")): return (b[1] + b[3]) / 2 / UP
    return None


def locate(d_in, out):
    D = Path(d_in); meta = json.loads((D / "meta.json").read_text()); texts = json.loads((D / "texts.json").read_text())
    res = {}
    for name, m in meta.items():
        t = texts.get(name)
        res.setdefault(m["id"], {"ticks": []})
        if not t: continue
        pos = match(t, m["axis"], m["target"])
        if pos is None: continue
        n = len(m["band"])
        if m["axis"] == "longitude" and m["side"] == "B": pass   # rows were flipped across, not along: x is along
        if m["axis"] == "latitude" and False: pass
        k = int(round(pos))
        band = np.array(m["band"]); lo, hi = max(0, k - SNAP), min(n, k + SNAP + 1)
        if hi > lo and band[lo:hi].max() >= 45: k = lo + int(np.argmax(band[lo:hi]))
        along = m["a0"] + m["p0"] + k
        across = m["rim_line"]["m"] * along + m["rim_line"]["c"]
        px = (along, across) if m["axis"] == "longitude" else (across, along)
        res[m["id"]]["ticks"].append({"side": m["side"], "axis": m["axis"], "target": m["target"],
                                      "pixel": [round(px[0], 1), round(px[1], 1)], "label_at": round(m["a0"] + m["p0"] + pos, 1)})
    Path(out).write_text(json.dumps(res, indent=1))
    print(len(res), "sheets,", sum(len(v["ticks"]) for v in res.values()), "ticks located from labels")


if __name__ == "__main__":
    if sys.argv[1] == "cut": cut(sys.argv[2], sys.argv[3:])
    else: locate(sys.argv[2], sys.argv[3])
