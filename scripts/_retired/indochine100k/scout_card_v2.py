"""Scout card v2 (docs/research/scout-card-v2.md): image features per 2nd-edition sheet, and a cross-validated test of
whether they predict trouble. Local files only. Run with the system python3 from the main checkout root:
  python3 scout_card_v2.py features OUT.json | test FEATURES.json OUT.json"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image

V = Path("work/indochine-100k")
MAIN = Path("~/Work/Projects/vietnam-map-archive/work/indochine-100k")
FRESH = Path("~/Work/Projects/vma-fresh-run/repo/work")
INWARD = {"NW": (1, 1), "NE": (-1, 1), "SE": (-1, -1), "SW": (1, -1)}
SEED = 20261222


def lab_chroma(rgb):
    a = rgb.astype(float) / 255.0
    a = np.where(a > 0.04045, ((a + 0.055) / 1.055) ** 2.4, a / 12.92)
    X = a @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])
    X = X / np.array([0.95047, 1.0, 1.08883])
    f = np.where(X > 0.008856, np.cbrt(X), 7.787 * X + 16 / 116)
    A = 500 * (f[..., 0] - f[..., 1]); B = 200 * (f[..., 1] - f[..., 2])
    return np.hypot(A, B)


def features():
    trial = json.loads((V / "grid-trial-561-refined.json").read_text())["sheets"]
    lines = json.loads((V / "corner-finder/sides/lines.json").read_text())
    acc = json.loads((MAIN / "tick-v3-all/accepts.json").read_text())
    ticks = {}
    for v in acc.values():
        if v["accepted"]: ticks.setdefault(v["map_id"], {"longitude": 0, "latitude": 0})[v["axis"]] += 1
    cards = {c["sheet"]: c for c in json.loads((FRESH / "placement/runs/indochine-100k/2026-12-17-fresh-e/triage-cards.json").read_text()) if c["edition"] == "2nd"}
    def sides(c):
        d = lambda p, q: float(np.hypot(*(np.array(c[p]) - np.array(c[q]))))
        return (d("NE", "NW") + d("SE", "SW")) / 2, (d("SW", "NW") + d("SE", "NE")) / 2
    std = [s for s in trial if s.get("rule") == "standard cell"]
    mw = float(np.median([sides(s["corners"])[0] for s in std])); mh = float(np.median([sides(s["corners"])[1] for s in std]))
    rows = {}
    for s in trial:
        sid = s["sheet"]; w, h = sides(s["corners"]); L = lines.get(sid) or {}
        counts, spac = [], []
        for k in "NESW":
            ls = (L.get(k) or {}).get("lines") or []; counts.append(len(ls))
            cs = [l["c"] for l in ls]; spac.append(max(cs) - min(cs) if len(cs) >= 2 else 0.0)
        fill, ink, black = [], [], 0.0
        for c, (sx, sy) in INWARD.items():
            p = MAIN / f"corner-refine-561/{sid}_{c}.png"
            if not p.exists(): continue
            im = np.asarray(Image.open(p).convert("RGB")); H, Wd = im.shape[:2]; cy, cx = H // 2, Wd // 2
            inn = im[cy:, cx:] if (sx, sy) == (1, 1) else im[cy:, :cx] if (sx, sy) == (-1, 1) else im[:cy, :cx] if (sx, sy) == (-1, -1) else im[:cy, cx:]
            out = im[:cy, :cx] if (sx, sy) == (1, 1) else im[:cy, cx:] if (sx, sy) == (-1, 1) else im[cy:, cx:] if (sx, sy) == (-1, -1) else im[cy:, :cx]
            fill.append(float((lab_chroma(inn) > 8).mean())); g = out.mean(axis=2); ink.append(float((g < 100).mean()))
            black = max(black, float((im.mean(axis=2) < 10).mean()))
        t = ticks.get(sid, {"longitude": 0, "latitude": 0}); card = cards.get(sid, {})
        lin = card.get("lineage") or {}
        yrs = lin.get("years") or [0]; scl = lin.get("survey_scales") or [0]
        nm = s["name"]
        rows[sid] = {"name": nm,
            "image": {"lines_min": min(counts), "lines_max": max(counts), "spacing_max": max(spac),
                      "fill_min": min(fill) if fill else 0.0, "fill_low_corners": sum(f < 0.05 for f in fill),
                      "ink_max": max(ink) if ink else 0.0, "black_max": black,
                      "w_ratio": w / mw, "h_ratio": h / mh, "aspect": w / h,
                      "ticks_lon": t["longitude"], "ticks_lat": t["latitude"]},
            "incumbent": {"half_E": float(nm.endswith("(E)")), "half_W": float(nm.endswith("(W)")),
                          "rule_standard": float(s.get("rule") == "standard cell"), "rule_long": float(bool(s.get("provisional"))),
                          "year_min": float(min(yrs)), "year_max": float(max(yrs)), "scale_min": float(min(scl)),
                          "n_missions": float(len(lin.get("missions") or []))}}
    return rows


def outcomes(rows):
    trial = json.loads((V / "grid-trial-561-refined.json").read_text())["sheets"]
    names = {}
    for s in trial: names.setdefault(s["name"], []).append(s["sheet"])
    r = json.loads((FRESH / "placement/runs/indochine-100k/2026-12-17-fresh-e/indochine-100k-2nd/routing.json").read_text())["to_person"]
    T1 = set()
    for key, v in r.items():
        if any(x.startswith("S3") for x in v["signals"]):
            if "[" in key:
                n, sh = key.rsplit(" [", 1); T1 |= {i for i in names.get(n, []) if i.startswith(sh.rstrip("]"))}
            else: T1 |= set(names.get(key, []))
    tf = json.loads((FRESH / "indochine-100k/tick-frame-561.json").read_text())["sheets"]
    T2 = {i for i, v in tf.items() if v.get("s20") != "pass"}
    T3 = {x[0] for x in json.loads((V.parent / "placement/looks/ref-vs-side-over12.json").read_text())}
    ids = sorted(rows)
    return {k: np.array([int(i in S) for i in ids]) for k, S in (("T1_declined_corner", T1), ("T2_tick_check", T2), ("T3_finders_differ", T3))}, ids


def test(feat_file, out_file):
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline
    from sklearn.model_selection import StratifiedKFold, cross_val_predict
    from sklearn.metrics import roc_auc_score
    rows = json.loads(Path(feat_file).read_text()); Y, ids = outcomes(rows)
    import os
    keep = os.environ.get("IMAGE_KEYS", "").split(",") if os.environ.get("IMAGE_KEYS") else list(rows[ids[0]]["image"])
    mats = {"image": np.array([[rows[i]["image"][k] for k in keep] for i in ids], float),
            "incumbent": np.array([list(rows[i]["incumbent"].values()) for i in ids], float)}
    mats["both"] = np.hstack([mats["image"], mats["incumbent"]])
    models = {"logistic": lambda: make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000)),
              "boosted": lambda: GradientBoostingClassifier(n_estimators=100, max_depth=2, random_state=SEED)}
    rng = np.random.default_rng(SEED); n = len(ids); boot = [rng.integers(0, n, n) for _ in range(2000)]
    res = {}
    for oname, y in Y.items():
        if os.environ.get("OUTCOMES") and oname[:2] not in os.environ["OUTCOMES"].split(","): continue
        res[oname] = {"positives": int(y.sum()), "of": n}
        pred = {}
        for mname, mk in models.items():
            for fname, X in mats.items():
                cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
                p = cross_val_predict(mk(), X, y, cv=cv, method="predict_proba")[:, 1]; pred[(mname, fname)] = p
                def auc(idx, p=p):
                    yy = y[idx]
                    return roc_auc_score(yy, p[idx]) if 0 < yy.sum() < len(yy) else np.nan
                a = roc_auc_score(y, p); bs = [auc(b) for b in boot]; lo, hi = np.nanpercentile(bs, [2.5, 97.5])
                res[oname][f"{mname}/{fname}"] = {"auc": round(float(a), 3), "ci95": [round(float(lo), 3), round(float(hi), 3)]}
        for mname in models:
            d = []
            for b in boot:
                yy = y[b]
                if 0 < yy.sum() < len(yy): d.append(roc_auc_score(yy, pred[(mname, "image")][b]) - roc_auc_score(yy, pred[(mname, "incumbent")][b]))
            lo, hi = np.percentile(d, [2.5, 97.5])
            res[oname][f"{mname}/image_minus_incumbent"] = {"diff": round(float(roc_auc_score(y, pred[(mname, 'image')]) - roc_auc_score(y, pred[(mname, 'incumbent')])), 3), "ci95": [round(float(lo), 3), round(float(hi), 3)]}
        names = keep
        res[oname]["single_feature_auc"] = {k: round(float(roc_auc_score(y, mats["image"][:, j])), 3) for j, k in enumerate(names)}
    Path(out_file).write_text(json.dumps(res, indent=1)); print(json.dumps({o: {k: v for k, v in r.items() if k != "single_feature_auc"} for o, r in res.items()}, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "features":
        rows = features(); Path(sys.argv[2]).write_text(json.dumps(rows)); print(len(rows), "sheets ->", sys.argv[2])
    else: test(sys.argv[2], sys.argv[3])
