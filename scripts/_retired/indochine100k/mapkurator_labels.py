"""mapKurator spotter-v2 on our margin pieces, scored like our two readers (rule: docs/research/mapkurator-labels.md).
python3 scripts/indochine100k/mapkurator_labels.py <folder of their json output: {coord,en}/{e1,e2}__<piece>.json>"""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, "scripts/indochine100k"); sys.path.insert(0, "work/placement")
import cell_from_print_both as B, cell_from_print_561 as X, grid_cells_561 as G
from pyproj import Transformer
INV = Transformer.from_crs(G.BONNE, "+proj=longlat +ellps=clrk80ign +no_defs", always_xy=True)

def offsets():
    """piece file name -> (edition tag, sheet, axis, x, y), rebuilt exactly as the two ocr() steps cut them."""
    at = {}
    for s, axis, b in X.crops("test"):
        p = X.O / f"{s}_{axis}.png"
        if not p.exists(): continue
        n = (lambda im: im.width if axis == "longitude" else im.height)(Image.open(p))
        for o in range(0, max(1, n - 150), 750):
            at[f"e2__{s}_{axis}_{o}.png"] = (s, axis, b[0] + (o if axis == "longitude" else 0), b[1] + (0 if axis == "longitude" else o))
    for s, k, axis, b in B.boxes("dev1"):
        im = Image.open(B.O / "strips" / f"{s}_dev1_{k}.png"); n = im.width if axis == "longitude" else im.height
        for o in range(0, max(1, n - 150), 750):
            at[f"e1__{s}_dev1_{k}_{o}.png"] = (s, axis, b[0] + (o if axis == "longitude" else 0), b[1] + (0 if axis == "longitude" else o))
    return at

def load(folder, at):
    """Their json -> our ocr format, split by edition: {tag: {sheet: {axis: [dict(x, y, texts=dict(lines, boxes))]}}}."""
    K = {"e1": {}, "e2": {}}
    for f in Path(folder).glob("*.json"):
        key = f.stem + ".png"
        if key not in at: continue
        s, axis, x, y = at[key]; d = json.loads(f.read_text())
        lines, boxes = [], []
        for i in (d.get("text") or {}):
            px, py = d["polygon_x"][i], d["polygon_y"][i]
            lines.append(d["text"][i]); boxes.append([min(px), min(py), max(px), max(py)])
        K[key[:2]].setdefault(s, {}).setdefault(axis, []).append(dict(x=x, y=y, texts=dict(lines=lines, boxes=boxes)))
    return K

PAT = {"longitude": [r"(1[01]\d)[Gg9.,;°]{1,2}(\d0)?"], "latitude": [r"([12]\d)[Gg9.,;°]{1,2}(\d0)?"]}
DIG = {"longitude": [r"(1[01]\d)['\"°]{0,2}(\d0)['\"°]{0,2}"], "latitude": [r"([12]\d)['\"°]{0,2}(\d0)['\"°]{0,2}"]}   # coordinate model: no G

def score(ss, R, Ks, C, first, D, digits):
    """Same scorer as the 16 Dec reader comparison; Ks = {name: general-reader-style texts}; also 'tick reader' from R."""
    out = {}
    for s in ss:
        q = C[s]; t = D[s]; X0, Y0 = (t[0] + 700, t[1] + 1000) if first else t
        P = np.array([q[c] for c in ("NW", "NE", "SE", "SW")], float); U = np.array([(0, 50), (37.5, 50), (37.5, 0), (0, 0)], float)
        A = np.linalg.lstsq(np.c_[P, np.ones(4)], U, rcond=None)[0]
        def g(x, y, ax):
            k = np.array([x, y, 1]) @ A; lo, la = INV.transform((X0 + k[0]) * 1000, (Y0 + k[1]) * 1000)
            return ((lo - G.PARIS) if ax == "longitude" else la) / G.GRADE
        for ax, ends in (("longitude", (q["NW"], q["NE"])), ("latitude", (q["SW"], q["NW"]))):
            a, b = [g(*e, ax) for e in ends]
            ticks = [round(v / 5, 1) for v in range(int(np.ceil(min(a, b) * 5 - 1e-6)), int(max(a, b) * 5 + 1e-6) + 1)]
            got = {"tick reader": {}}
            for r in R[s].get(ax, []): got["tick reader"].setdefault(round(r["value"], 1), []).append(abs(g(r["x"], r["y"], ax) - r["value"]) <= .015)
            for name, K in Ks.items():
                pats = PAT[ax] + (DIG[ax] if name in digits else []); m_ = got.setdefault(name, {})
                for p in (K.get(s) or {}).get(ax, []):
                    for l, bx in zip(p["texts"]["lines"], p["texts"]["boxes"]):
                        z = l.strip().replace(" ", "").strip("*'`´.-_°\"")
                        m = next((mm for pt in pats for mm in [re.fullmatch(pt, z)] if mm), None)
                        if m:
                            v = int(m[1]) + int(m[2] or 0) / 100
                            m_.setdefault(round(v, 1), []).append(abs(g(p["x"] + (bx[0] + bx[2]) / 2, p["y"] + (bx[1] + bx[3]) / 2, ax) - v) <= .015)
            got["ours together"] = {v: got["tick reader"].get(v, []) + got["general OCR"].get(v, []) for v in set(got["tick reader"]) | set(got["general OCR"])}
            for nm in [n for n in Ks if n.startswith("mapKurator")]:
                got[f"ours + {nm}"] = {v: got["ours together"].get(v, []) + got[nm].get(v, []) for v in set(got["ours together"]) | set(got[nm])}
            for name, r in got.items():
                o = out.setdefault((ax, name), [0, 0, 0]); o[0] += sum(any(r.get(v, [])) for v in ticks); o[1] += len(ticks); o[2] += sum(not any(z) for z in r.values())
    return {f"{k[0]} | {k[1]}": dict(right=a, of=n, share=round(a / n, 3), misfit=w) for k, (a, n, w) in sorted(out.items())}

if __name__ == "__main__":
    root = Path(sys.argv[1]); at = offsets(); print("pieces known", len(at))
    M = {f"mapKurator {m}": load(root / m, at) for m in ("coord", "en")}
    D2 = X.J(X.O / "draw.json"); D1 = B.J(B.O / "draw.json")
    res = {}
    for tag, ss, R, K, C, first, D in (("2nd edition, 30 test sheets", D2["sets"]["test"], X.J(X.O / "reads-test.json"), X.J(X.O / "ocr-test.json"), X.corners(), False, {s: v["true"] for s, v in D1["info"].items()}),
                                        ("1st edition, 20 development sheets", D1["sets"]["dev1"], B.J(B.O / "reads-dev1.json"), B.J(B.O / "ocr-dev1.json"), B.corners1(), True, {s: v["true"] for s, v in D1["info"].items()})):
        e = "e1" if first else "e2"
        res[tag] = score(ss, R, {"general OCR": K, **{n: m[e] for n, m in M.items()}}, C, first, D, {"mapKurator coord"})
        print(tag); [print(f"  {k:42s} {v['right']}/{v['of']} = {v['share']:.0%}  misfit {v['misfit']}") for k, v in res[tag].items()]
    Path("work/indochine-100k/mapkurator-labels.json").write_text(json.dumps(res, indent=1))
