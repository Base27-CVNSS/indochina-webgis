"""Both editions: cell from the print alone, from cached tiles only (no network). Rule: docs/research/cell-from-print-both.md
  PYTHONPATH=work/placement:scripts/indochine100k python3 cell_from_print_both.py draw
  python3 ... strips <set> ; <train venv>/python ... read <set> ; python3 ... ocr <set> ; python3 ... score <set>
  sets: gaps rest (2nd edition) ; dev1 test1 stop1 (1st edition)"""
import hashlib, json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from PIL import Image
import cell_from_print_561 as X
W, MW, J = X.W, X.MW, X.J; O = W / "cell-from-print-both"; CACHE = Path(".tile_cache/ocr")
BASE = "https://iiif.maparchive.vn/iiif/"

def corners1():
    Q = defaultdict(dict)
    for a in J(W / "corner-audit-325/model-v2/corners-all.json"):
        if a["ok"] and a.get("new"): Q[a["sid"]][a["c"]] = a["new"]
    return dict(Q)

def draw():
    O.mkdir(exist_ok=True); d = J(X.O / "draw.json"); C = X.corners(); done = [s for k in d["sets"].values() for s in k]
    trial = {s["sheet"]: s for s in J(W / "grid-trial-561-refined.json")["sheets"]}; import grid_trial_561 as G
    info = {s: dict(name=t["name"], std=t["rule"] == "standard cell", true=[t["rect_km"][0], t["rect_km"][2]] if t.get("rect_km") else None,
                    catalogue=[G.G.CELLS[s]["x_left"], G.G.CELLS[s]["y_bottom"]] if s in G.G.CELLS else None) for s, t in trial.items()}
    from old_runner import route_325 as R
    S = R.sheets(); run = J("work/placement/runs/indochine-100k/2026-12-16-corpus-m/indochine-100k-1st/routing.json"); C1 = corners1()
    print({k: (type(v).__name__, len(v) if hasattr(v, "__len__") else v) for k, v in run.items()}); placed = set(run["placed"]); good, stop = [], []
    for s, v in sorted(S.items()):
        r = v["rect"]; std = bool(r) and abs(r["NE"][0] - r["NW"][0] - 37500) < 400 and abs(r["NW"][1] - r["SW"][1] - 50000) < 400
        info[s] = dict(name=v["name"], std=std, true=[round(r["NW"][0] / 1000 * 2) / 2, round(r["SW"][1] / 1000)] if r else None,
                       catalogue=[v["record_nw"][0], v["record_nw"][1] - 50] if v["record_nw"] else None, source=v["frame_source"])
        if len(C1.get(s, {})) < 4: continue
        (good if std and (v["name"] in placed or s in placed) else stop).append(s)
    dev = random.Random(20261217).sample(good, 20)
    D = dict(gaps=done, rest=[s for s in C if s not in done], dev1=dev, test1=[s for s in good if s not in dev], stop1=stop)
    (O / "draw.json").write_text(json.dumps(dict(sets=D, info=info), indent=1, ensure_ascii=False)); print({k: len(v) for k, v in D.items()})

def first(which): return which.endswith("1")

def boxes(which):
    if not first(which): C = X.corners(); return [(s, a, "longitude" if a == "longitude" else "latitude", b) for s in J(O / "draw.json")["sets"][which] for a, b in X.strips(s, C).items()]
    C = corners1(); out = []
    for s in J(O / "draw.json")["sets"][which]:
        q = C[s]; xs = [p[0] for p in q.values()]; ys = [p[1] for p in q.values()]; m, o, i = 220, 230, 20
        for k, ax, b in (("top", "longitude", (min(xs) - m, min(q["NW"][1], q["NE"][1]) - o, max(xs) + m, max(q["NW"][1], q["NE"][1]) + i)),
                         ("bottom", "longitude", (min(xs) - m, min(q["SW"][1], q["SE"][1]) - i, max(xs) + m, max(q["SW"][1], q["SE"][1]) + o)),
                         ("left", "latitude", (min(q["NW"][0], q["SW"][0]) - o, min(ys) - m, max(q["NW"][0], q["SW"][0]) + i, max(ys) + m)),
                         ("right", "latitude", (min(q["NE"][0], q["SE"][0]) - i, min(ys) - m, max(q["NE"][0], q["SE"][0]) + o, max(ys) + m))):
            out.append((s, k, ax, [max(0, int(v)) for v in b]))
    return out

def strips(which):
    from vma_place import tiles as TL
    P = O / "strips"; P.mkdir(exist_ok=True, parents=True); cov = []
    t0 = min(p.stat().st_mtime for p in X.O.glob("*_longitude.png")) - 120 if which == "gaps" else None    # today's fetch began here; hidden in 'gaps' (dev set only: on a clean machine there is no such file)
    for s, k, ax, b in boxes(which):
        u = TL.plan([(BASE + s, b[0], b[1], b[2] - b[0], b[3] - b[1], b[2] - b[0], "default")], crop_cache=False)["tile_urls"]
        im = Image.new("RGB", (b[2] - b[0], b[3] - b[1]), "white"); n = 0
        for url in u:
            p = CACHE / f"l0_{hashlib.md5(url.encode()).hexdigest()}.jpg"
            if not p.exists() or which == "gaps" and p.stat().st_mtime > t0: continue
            x, y, w, h = map(int, url.split("/")[-4].split(",")); t = Image.open(p).convert("RGB"); n += 1
            im.paste(t if t.size == (w, h) else t.resize((w, h)), (x - b[0], y - b[1]))
        if n == 0: raise SystemExit(f"print vote: strip {s} {k} has none of its {len(u)} tiles in {CACHE} (fetch them or check VMA_TILE_CACHE)")   # fail loud (OPTIMISE-PLAN step 1); some missing tiles stay allowed: the method was tested with blanks
        cov.append(n / max(1, len(u))); im.save(P / f"{s}_{which}_{k}.png")
    print(which, len(cov), "strips, coverage quartiles", np.percentile(cov, [0, 25, 50, 75, 100]).round(2))

_W = {}
def _read_init(which, folder):
    import torch; torch.set_num_threads(1)
    from tick_nn import load, lexicon, VOCAB
    net = load(str(MW / "tick-nn3/weights.pt")); LEX = {}
    for axis in ("longitude", "latitude"):
        lex = lexicon(axis); LEX[axis] = (lex, torch.tensor([VOCAB.index(c) + 1 for _, _, t in lex for c in t]), torch.tensor([len(t) for _, _, t in lex]), [i for i, (_, f, _) in enumerate(lex) if f == "full"])
    _W.update(net=net, LEX=LEX, which=which, O=Path(folder))

def _read_one(job):
    """Grade labels in one saved strip; one worker process reads whole strips."""
    s, k, axis, b = job
    return labels_in(np.array(Image.open(_W["O"] / "strips" / f"{s}_{_W['which']}_{k}.png").convert("L")), axis, b)

def labels_in(g0, axis, b):
    """Grade labels in one strip (grey), with no expected value. b: the strip's top left corner on the scan."""
    import torch; from tick_nn import tensor, label_region, decode, VOCAB; from tick_nn_v2 import split_chain; import tick_locate as L; from tick_v3 import enhance
    from tick_score_v2 import _CTC
    net, LEX = _W["net"], _W["LEX"]
    if g0.min() == 255: return None
    g = enhance(g0); bl = L.blobs(g); seen, R = set(), []; lex, flat, lens, ok = LEX[axis]
    for ch in (q for c in L.chains(g, bl) for q in split_chain(c)):
        if not 3 <= len(ch) <= 12 or tuple(ch) in seen: continue
        seen.add(tuple(ch))
        with torch.no_grad():
            lp = net(tensor(label_region(g, ch))[None])[:, 0]; T = lp.shape[0]
            ll = -_CTC(lp[:, None, :].expand(T, len(lex), lp.shape[1]), flat, torch.full((len(lex),), T), lens, blank=0, reduction="none")
            free = decode(lp)[0]; ft = torch.tensor([VOCAB.index(c) + 1 for c in free], dtype=torch.long)
            lf = -_CTC(lp[:, None, :], ft[None], torch.tensor([T]), torch.tensor([len(free)]), blank=0, reduction="none")[0].item() if free else 0.
        i = max(ok, key=lambda j: float(ll[j])); rest = ll.clone(); rest[i] = -1e9
        if float(ll[i] - rest.max()) < X.TAU or float(ll[i]) - lf < X.GATE: continue
        x0, y0, x1, y1 = L.box(ch); R.append(dict(value=lex[i][0], x=b[0] + (x0 + x1) / 2, y=b[1] + (y0 + y1) / 2, margin=round(float(ll[i] - rest.max()), 1)))
    return R

def read(which):
    """Grade labels by the frozen tick reader; same cut-offs as the 2nd-edition test. Strips are read in parallel
    (VMA_READ_WORKERS, default 6; 1 = in this process) and merged in the original order, so the output is the same file."""
    import os, multiprocessing as mp
    jobs = boxes(which); n = int(os.environ.get("VMA_READ_WORKERS", "6")); out = {}
    if n <= 1:
        _read_init(which, str(O)); res = [_read_one(j) for j in jobs]
    else:
        with mp.get_context("spawn").Pool(n, initializer=_read_init, initargs=(which, str(O))) as pool: res = pool.map(_read_one, jobs, chunksize=4)
    for (s, k, axis, b), R in zip(jobs, res):
        if R is not None: out.setdefault(s, {}).setdefault(axis, []).extend(R)
    (O / f"reads-{which}.json").write_text(json.dumps(out)); print(which, "read", len(out))

def ocr(which):
    from old_runner import ocr as OC
    P = O / "pieces"; P.mkdir(exist_ok=True); at = {}; D = {}
    for s, k, axis, b in boxes(which):
        im = Image.open(O / "strips" / f"{s}_{which}_{k}.png"); wide = axis == "longitude"; n = im.width if wide else im.height
        for o in range(0, max(1, n - 150), 750):
            box = (o, 0, min(n, o + 900), im.height) if wide else (0, o, im.width, min(n, o + 900)); q = im.crop(box)
            if np.asarray(q.convert("L")).min() == 255: continue
            f = P / f"{s}_{which}_{k}_{o}.png"; q.save(f); at[str(f)] = (s, axis, b[0] + box[0], b[1] + box[1])
    if first(which):                                                       # sideways up values: corner crops turned both ways
        for s in J(O / "draw.json")["sets"][which]:
            for c in ("NW", "NE", "SE", "SW"):
                f0 = W / "corner-audit-325/crops" / f"{s}_{c}.png"
                if f0.exists():
                    for r in (90, 270):
                        f = P / f"{s}_{c}_{r}.png"
                        Image.open(f0).convert("RGB").rotate(r, expand=True).save(f)
                        at[str(f)] = (s, f"side-{c}-{r}", 0, 0)
    for f, T in OC.read([Path(k) for k in at], "margin-v1").items():
        s, axis, x, y = at[f]; D.setdefault(s, {}).setdefault(axis, []).append(dict(x=x, y=y, texts=T))
    (O / f"ocr-{which}.json").write_text(json.dumps(D, ensure_ascii=False)); print(which, len(at), "pieces")

def lines1(q, R, K):
    """1st-edition readings: [(key, kind, value, px place)]; grades at their tick, corner km values at their corner."""
    L = {}; cen = {c: np.array(p, float) for c, p in q.items()}
    for ax, P in R.items():
        for r in P: L[(ax, r["value"])] = (ax, r["value"], (r["x"], r["y"]))
    for ax, P in K.items():
        for p in P:
            T = p["texts"]
            for t, b in zip(T["lines"], T["boxes"]):
                t = t.strip().replace(" ", "").strip("*'`´.-_"); at = (p["x"] + (b[0] + b[2]) / 2, p["y"] + (b[1] + b[3]) / 2)
                m = re.fullmatch(r"\D?(\d{1,3})(?:[Kk¥￥](5?)0{0,2}|[-.:*]?(5)00)", t)
                if m and int(m[1]) <= 900:
                    v = int(m[1]) + (.5 if m[2] or m[3] else 0)
                    c = ax[5:7] if ax.startswith("side") else min(cen, key=lambda k: np.hypot(*(cen[k] - at)))
                    if ax.startswith("side") or np.hypot(*(cen[c] - at)) <= NEAR: L[("k" + c, v)] = ("k" + c, v, tuple(cen[c]))
                if ax in ("longitude", "latitude"):
                    raw = t.strip("°"); c = min(cen, key=lambda k: np.hypot(*(cen[k] - at))); far = np.hypot(*(cen[c] - at))
                    if re.fullmatch(r"\d{2,3}", raw) and int(raw) % 50 == 0 and far <= 130: L[("k" + c, int(raw))] = ("k" + c, int(raw), tuple(cen[c]))   # K lost
                    if re.fullmatch(r"[2468]0", raw): L[("m" + ax, int(raw), round(at[0 if ax == "longitude" else 1] / 300))] = ("m" + ax, int(raw) / 100, at)   # minutes alone
                    m = re.fullmatch(r"(1[01]\d)[Gg9.,;°]{1,2}(\d0)?" if ax == "longitude" else r"([12]\d)[Gg9.,;°]{1,2}(\d0)?", t)
                    if m: v = int(m[1]) + int(m[2] or 0) / 100; L.setdefault((ax, v), (ax, v, at))
    return list(L.values())

NEAR = 300
def vote1(q, R, K):
    import grid_cells_561 as G; from pyproj import Transformer
    INV = Transformer.from_crs(G.BONNE, "+proj=longlat +ellps=clrk80ign +no_defs", always_xy=True)
    xs = [np.mean([q["NW"][0], q["SW"][0]]), np.mean([q["NE"][0], q["SE"][0]])]
    P = np.array([q[c] for c in ("NW", "NE", "SE", "SW")], float); U = np.array([(0, 50), (37.5, 50), (37.5, 0), (0, 0)], float)
    A = np.linalg.lstsq(np.c_[P, np.ones(4)], U, rcond=None)[0]; L = lines1(q, R, K); out = []
    if not L: return []
    km = np.array([[*p, 1] for _, _, p in L]) @ A
    for k in range(-2, 34):
        for m in range(-2, 38):
            X0, Y0 = 37.5 * (k - 18), 50 * (m - 20); hit = dict(longitude=set(), latitude=set()); lon, lat = INV.transform((X0 + 700 + km[:, 0]) * 1000, (Y0 + 1000 + km[:, 1]) * 1000)
            for (ax, v, _), lo, la in zip(L, lon, lat):
                if ax[0] == "k":
                    if abs(X0 + (37.5 if ax[2] == "E" else 0)) == v: hit["longitude"].add(("km", v))
                    if abs(Y0 + (50 if ax[1] == "N" else 0)) == v: hit["latitude"].add(("km", v))
                elif ax[0] == "m":
                    g = ((lo - G.PARIS) if ax[1:] == "longitude" else la) / G.GRADE
                    if abs((g - v + .5) % 1 - .5) <= X.TOL: hit[ax[1:]].add(("grade", round(g * 10) / 10))
                elif abs(((lo - G.PARIS) if ax == "longitude" else la) / G.GRADE - v) <= X.TOL: hit[ax].add(("grade", v))
            n = [len(hit["longitude"]), len(hit["latitude"])]
            if sum(n): out.append((sum(n), n[0], n[1], X0, float(Y0)))
    return sorted(out, reverse=True)

def score(which):
    d = J(O / "draw.json"); R = J(O / f"reads-{which}.json"); KR = J(O / f"ocr-{which}.json"); C = corners1() if first(which) else X.corners(); rows = []
    for s in d["sets"][which]:
        i = d["info"][s]; r, k = R.get(s, {}), KR.get(s, {})
        v = [tuple(float(x) for x in c) for c in (vote1 if first(which) else X.vote)(C[s], r, k)]
        good = [c for c in v if c[1] >= 2 and c[2] >= 2]; a = good[0] if good and all(good[0][0] - c[0] >= 2 for c in v if c != good[0]) else None
        rows.append(dict(sheet=s, name=i["name"], std=i["std"], answer=a and list(a[3:]), agree=a and list(a[1:3]), best=v[:2], true=i["true"], catalogue=i["catalogue"],
                         verdict="no answer" if a is None else "placed cell" if list(a[3:]) == i["true"] else "catalogue cell" if list(a[3:]) == i["catalogue"] else "OTHER"))
        if rows[-1]["verdict"] not in ("placed cell",) and (which not in ("rest", "test1") or a): print(f"{i['name']:24s} std {i['std']} true {i['true']} cat {i['catalogue']} best {v[:2]} {rows[-1]['verdict']}")
    print(which, "standard", dict(Counter(r["verdict"] for r in rows if r["std"])), "odd", dict(Counter(r["verdict"] for r in rows if not r["std"])))
    (O / f"score-{which}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))

def fetch_rest():
    """Tuệ's yes 16 Dec: fetch the missing edge tiles of the 2nd-edition sheets with no answer (tiles.maparchive.vn only); they become set 'rest2'."""
    import os; assert os.environ.get("VMA_TILES_R2") == "1"; sys.path.insert(0, str(Path("work/core").resolve()))
    from vma_core import iiif as V
    n = [0]; get = V._vma_get
    def only(u, *a, **k): assert u.startswith("https://tiles.maparchive.vn/"), u; n[0] += 1; return get(u, *a, **k)
    V._vma_get = only
    na = [r["sheet"] for r in J(O / "score-rest.json") if r["verdict"] == "no answer"]
    d = J(O / "draw.json"); d["sets"]["rest2"] = na; (O / "draw.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
    for i, (s, k, ax, b) in enumerate(boxes("rest2")):
        st = {}; V.fetch_crop_level0(BASE + s, b[0], b[1], b[2] - b[0], b[3] - b[1], b[2] - b[0], stats=st, max_workers=4)
        if st.get("coverage", 0) < 1: print("incomplete", s, k, st, flush=True)
        if i % 50 == 0: print(i, "strips,", n[0], "requests", flush=True)
    print("rest2", len(na), "sheets,", n[0], "requests")

if __name__ == "__main__":
    f = sys.argv[1]; globals()[f](*sys.argv[2:])
