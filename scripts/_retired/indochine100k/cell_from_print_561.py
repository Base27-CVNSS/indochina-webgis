"""2nd edition: the cell from the printed grade labels alone, no expected value. Rule: docs/research/cell-from-print-561.md
  PYTHONPATH=work/placement:scripts/indochine100k python3 cell_from_print_561.py draw | plan <set> | fetch <set>      (VMA_TILES_R2=1 for fetch)
  <train venv>/python cell_from_print_561.py read <set> ; python3 cell_from_print_561.py score <set>       sets: dev test misfiled six"""
import csv, json, os, random, sys
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
W = Path("work/indochine-100k"); O = W / "cell-from-print"
from vma_place.paths import MW
OUT, IN = 230, 20                                       # strip: px outside and inside the neatline
TOL, TAU, GATE, KM = .015, 3., -1., .6                    # grades; reader cut-offs; km
J = lambda p: json.loads(Path(p).read_text())
def corners(): return {s: {c: v["px"] for c, v in d.items()} for s, d in J(W / "corners-refined-all-561.json").items()}

def draw():
    trial = {s["sheet"]: s for s in J(W / "grid-trial-561-refined.json")["sheets"]}; run = J("work/placement/runs/indochine-100k/2026-12-16-corpus-m/indochine-100k-2nd/routing.json")
    placed = {v["sheet"] for v in run["placed"].values()}; grp = {}
    for v in J(MW / "tick-v3-all/accepts.json").values(): grp[v["map_id"]] = v["group"]
    std = sorted(s for s in placed if trial[s]["rule"] == "standard cell"); r = random.Random(20261216)
    D = dict(dev=r.sample([s for s in std if grp.get(s) == "train_val"], 8), test=r.sample([s for s in std if grp.get(s) == "test"], 30))
    import grid_trial_561 as G
    D["misfiled"] = [s for s in trial if s[:8] in G.MOVED]
    D["six"] = [v["sheet"] if "sheet" in v else k for k, v in ()] or [s for s, t in trial.items() if "S18" in json.dumps(run["to_person"].get(t["name"], ""))]
    info = {s: dict(name=trial[s]["name"], rule=trial[s]["rule"], true=trial[s]["rect_km"], catalogue=[G.G.CELLS[s]["x_left"], G.G.CELLS[s]["y_bottom"]]) for k in D for s in D[k]}
    (O / "draw.json").write_text(json.dumps(dict(sets=D, info=info), indent=1, ensure_ascii=False)); print({k: len(v) for k, v in D.items()}, {info[s]["name"]: info[s]["rule"] for s in D["six"]})

def strips(s, C):
    c = C[s]; x0, x1 = min(c["NW"][0], c["SW"][0]), max(c["NE"][0], c["SE"][0]); y0, y1 = min(c["NW"][1], c["NE"][1]), max(c["SW"][1], c["SE"][1])
    top = [c["NW"][0] - 60, y0 - OUT, c["NE"][0] + 60, max(c["NW"][1], c["NE"][1]) + IN]; left = [x0 - OUT, c["NW"][1] - 60, max(c["NW"][0], c["SW"][0]) + IN, c["SW"][1] + 60]
    return {k: [max(0, int(v[0])), max(0, int(v[1])), int(v[2]), int(v[3])] for k, v in (("longitude", top), ("latitude", left))}

def crops(which):
    C = corners(); return [(s, a, b) for s in J(O / "draw.json")["sets"][which] for a, b in strips(s, C).items()]

def plan(which):
    from vma_place import tiles as TL
    L = [("https://iiif.maparchive.vn/iiif/" + s, b[0], b[1], b[2] - b[0], b[3] - b[1], b[2] - b[0], "default") for s, a, b in crops(which)]
    p = TL.plan(L, crop_cache=False); print(which, {k: v for k, v in p.items() if k != "tile_urls"})

def fetch(which):
    assert os.environ.get("VMA_TILES_R2") == "1"; sys.path.insert(0, str(Path("work/core").resolve()))
    from vma_core import iiif as V
    n = [0]; get = V._vma_get
    def only(u, *a, **k): assert u.startswith("https://tiles.maparchive.vn/"), u; n[0] += 1; return get(u, *a, **k)
    V._vma_get = only
    for s, a, b in crops(which):
        p = O / f"{s}_{a}.png"
        if p.exists(): continue
        st = {}; im = V.fetch_crop_level0("https://iiif.maparchive.vn/iiif/" + s, b[0], b[1], b[2] - b[0], b[3] - b[1], b[2] - b[0], stats=st, max_workers=4)
        if st.get("coverage", 0) < 1: print("incomplete", s, a, st); continue
        im.save(p)
    print(which, "requests", n[0])

def read(which):
    """Every label the frozen reader reads in a strip, with its place: no expected value anywhere."""
    import torch; from tick_nn import load, lexicon, tensor, label_region, decode, VOCAB; from tick_nn_v2 import split_chain; import tick_locate as L; from tick_v3 import enhance
    from tick_score_v2 import _CTC; net = load(str(MW / "tick-nn3/weights.pt")); C = corners(); out = {}
    for s, axis, b in crops(which):
        p = O / f"{s}_{axis}.png"
        if not p.exists(): continue
        g = enhance(np.array(Image.open(p).convert("L"))); bl = L.blobs(g); seen, R = set(), []
        lex = lexicon(axis); flat = torch.tensor([VOCAB.index(c) + 1 for _, _, t in lex for c in t]); lens = torch.tensor([len(t) for _, _, t in lex])
        for ch in (q for c in L.chains(g, bl) for q in split_chain(c)):
            if not 3 <= len(ch) <= 12 or tuple(ch) in seen: continue
            seen.add(tuple(ch))
            with torch.no_grad():
                lp = net(tensor(label_region(g, ch))[None])[:, 0]; T = lp.shape[0]
                ll = -_CTC(lp[:, None, :].expand(T, len(lex), lp.shape[1]), flat, torch.full((len(lex),), T), lens, blank=0, reduction="none")
                free = decode(lp)[0]; ft = torch.tensor([VOCAB.index(c) + 1 for c in free], dtype=torch.long)
                lf = -_CTC(lp[:, None, :], ft[None], torch.tensor([T]), torch.tensor([len(free)]), blank=0, reduction="none")[0].item() if free else 0.
            ok = [i for i, (_, f, _) in enumerate(lex) if f == "full"]; i = max(ok, key=lambda k: float(ll[k])); rest = ll.clone(); rest[i] = -1e9
            if float(ll[i] - rest.max()) < TAU or float(ll[i]) - lf < GATE: continue
            x0, y0, x1, y1 = L.box(ch); R.append(dict(value=lex[i][0], x=b[0] + (x0 + x1) / 2, y=b[1] + (y0 + y1) / 2, margin=round(float(ll[i] - rest.max()), 1)))
        out.setdefault(s, {})[axis] = R; print(s[:8], axis, sorted((r["value"], round(r["x"]), round(r["y"])) for r in R), flush=True)
    (O / f"reads-{which}.json").write_text(json.dumps(out, indent=1))

def ocr(which):
    """General text reader on the strips cut in pieces: all texts with their place (km numbers are read from these)."""
    from old_runner import ocr as OC
    P = O / "pieces"; P.mkdir(exist_ok=True); at = {}; D = {}
    for s, axis, b in crops(which):
        p = O / f"{s}_{axis}.png"
        if not p.exists(): continue
        im = Image.open(p).convert("RGB"); n = im.width if axis == "longitude" else im.height
        for o in range(0, max(1, n - 150), 750):
            q = P / f"{s}_{axis}_{o}.png"; box = (o, 0, min(n, o + 900), im.height) if axis == "longitude" else (0, o, im.width, min(n, o + 900))
            if not q.exists(): im.crop(box).save(q)
            at[str(q)] = (s, axis, b[0] + box[0], b[1] + box[1])
    for f, T in OC.read([Path(k) for k in at], "margin-v1").items():
        s, axis, x, y = at[f]; D.setdefault(s, {}).setdefault(axis, []).append(dict(x=x, y=y, texts=T))
    (O / f"ocr-{which}.json").write_text(json.dumps(D, ensure_ascii=False)); print(which, len(at), "pieces")

def km_reads(K):
    """Printed km numbers (520, 1590, 512K5, 1600K) among the general reader's texts: {axis: [(value, x, y)]}."""
    import re; out = {}
    for axis, P in (K or {}).items():
        for p in P:
            T = p["texts"]
            for t, b in zip(T["lines"], T["boxes"]):
                m = re.fullmatch(r"(\d{2,4})(?:([Kk%])(5?))?", t.strip().replace(" ", "").rstrip(".°'"))
                if not m: continue
                v = int(m[1]) + (.5 if m[3] else 0)
                if v > 1850 or (not m[2] and v % 10): continue
                out.setdefault(axis, []).append((v, p["x"] + (b[0] + b[2]) / 2, p["y"] + (b[1] + b[3]) / 2))
    return out

def vote(q, R, K=None):
    """Every lattice cell: how many readings on each axis lie where that cell puts them."""
    import grid_cells_561 as G; from pyproj import Transformer
    INV = Transformer.from_crs(G.BONNE, "+proj=longlat +ellps=clrk80ign +no_defs", always_xy=True)
    P = np.array([q[c] for c in ("NW", "NE", "SE", "SW")], float); U = np.array([(0, 50), (37.5, 50), (37.5, 0), (0, 0)], float)
    A = np.linalg.lstsq(np.c_[P, np.ones(4)], U, rcond=None)[0]; out = []
    best = {}                                                              # one reading per value: the clearest
    for ax in ("longitude", "latitude"):
        for r in R.get(ax, []):
            if r["margin"] > best.get((ax, r["value"]), {"margin": -1})["margin"]: best[ax, r["value"]] = r
    L = [(ax, v, (r["x"], (q["NW"][1] + q["NE"][1]) / 2) if ax == "longitude" else ((q["NW"][0] + q["SW"][0]) / 2, r["y"])) for (ax, v), r in best.items()]
    E = {(ax, round(v, 1), round((x if ax == "longitude" else y) / 100)): ("k" + ax, v, (x, (q["NW"][1] + q["NE"][1]) / 2) if ax == "longitude" else ((q["NW"][0] + q["SW"][0]) / 2, y)) for ax, P in km_reads(K).items() for v, x, y in P}
    L += list(E.values())
    if not L: return []
    km = np.array([[*p, 1] for _, _, p in L]) @ A
    for k in range(-2, 34):
        for m in range(-2, 38):
            lon, lat = INV.transform((25 + 37.5 * k + km[:, 0]) * 1000, (50 * m + km[:, 1]) * 1000)
            n = dict(longitude=0, latitude=0)
            hit = dict(longitude=set(), latitude=set())                       # a value counts once
            for (ax, v, _), lo, la, (kx, ky) in zip(L, lon, lat, km):
                if ax[0] == "k":
                    if abs((25 + 37.5 * k + kx if ax == "klongitude" else 50 * m + ky) - v) <= KM: hit[ax[1:]].add(("km", v))
                elif abs(((lo - G.PARIS) if ax == "longitude" else la) / G.GRADE - v) <= TOL: hit[ax].add(("grade", v))
            n = {a: len(h) for a, h in hit.items()}
            if sum(n.values()): out.append((sum(n.values()), n["longitude"], n["latitude"], 25 + 37.5 * k, 50. * m))
    return sorted(out, reverse=True)

def score(which):
    d = J(O / "draw.json"); R = J(O / f"reads-{which}.json"); C = corners(); rows = []; KR = J(O / f"ocr-{which}.json")
    for s in d["sets"][which]:
        i = d["info"][s]; v = [tuple(float(x) for x in c) for c in vote(C[s], R.get(s, {}), KR.get(s))]; true = [i["true"][0], i["true"][2]]
        good = [c for c in v if c[1] >= 2 and c[2] >= 2]; a = good[0] if good and all(good[0][0] - c[0] >= 2 for c in v if c != good[0]) else None
        n = [len({r["value"] for r in R.get(s, {}).get(x, [])}) for x in ("longitude", "latitude")]
        rows.append(dict(sheet=s, name=i["name"], read=n, answer=a and list(a[3:]), agree=a and list(a[1:3]), runner_up=v[1][0] if len(v) > 1 else 0, true=true, catalogue=i["catalogue"],
                         verdict="no answer" if a is None else "true cell" if list(a[3:]) == true else "catalogue cell" if list(a[3:]) == i["catalogue"] else "WRONG"))
        print(f"{i['name']:22s} read lon/lat {n} best {v[:2]} -> {rows[-1]['verdict']}")
    from collections import Counter
    print(which, dict(Counter(r["verdict"] for r in rows))); (O / f"score-{which}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    f = sys.argv[1]; globals()[f](*sys.argv[2:])
