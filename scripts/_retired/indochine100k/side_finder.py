"""Unified side finder (development; docs/research/side-finder.md). One finder for both editions, after MapEdge
(Meijers & Schoonman 2024): sample the frame along each whole side, keep only lines that run straight along most of it,
and take the corners where the chosen side lines cross. Short margin lines and km label rows near the corners do not run
along the whole side, so they drop out.

  python3 side_finder.py lines            -> corner-finder/sides/lines.json (every long line on every side, no choice made)
  python3 side_finder.py look             -> where the current corners sit among those lines (development, per edition)

Reads cached half-resolution tiles only (scale factor 2; every sheet is cached whole at that level; no network).
Lines are found at half resolution; all outputs are in full-resolution pixels."""
import hashlib, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[2]; T = REPO / "work/indochine-100k"; CF = T / "corner-finder"
OUT = CF / "sides"; OUT.mkdir(exist_ok=True)
CACHE = REPO / ".tile_cache/ocr"
TS = 256
SF = 2               # tile level read; every sheet is cached whole at scale factor 2
STEP = 32            # half-res px between sample points along a side
ENDS = 0.08          # skip this share of the side at each end (corner furniture: km labels, margin lines)
HALF = 75            # half-res px: profile reaches 150 full-res px either side of the rough line
THICK = 24           # half-res px: profile averaged over this many px along the side
SLOPE = 0.02         # max tilt of a line against the rough side (about 1.1 degrees)
TOL = 1.0            # half-res px: a peak supports a line if within this distance
PROM = 8.0           # v2: grey levels a peak must stand above its surroundings
LONG = 0.6           # a line must be supported at this share of the sample points to count as long
SIDES = (("N", "NW", "NE"), ("E", "NE", "SE"), ("S", "SE", "SW"), ("W", "SW", "NW"))
INWARD = {"N": 1, "S": -1, "W": 1, "E": -1}   # sign of the offset that points into the map


class Tiles:
    def __init__(self, sid):
        info = json.load(open(CF / f"img/{sid}.info.json"))
        self.FW, self.FH, self.base, self.mem = info["width"], info["height"], "https://iiif.maparchive.vn/iiif/" + sid, {}
        self.W, self.H = math.ceil(self.FW / SF), math.ceil(self.FH / SF)   # half-res size

    def tile(self, tx, ty):
        if (tx, ty) not in self.mem:
            fx, fy = tx * SF, ty * SF; fw, fh = min(TS * SF, self.FW - fx), min(TS * SF, self.FH - fy)
            u = f"{self.base}/{fx},{fy},{fw},{fh}/{math.ceil(fw / SF)},{math.ceil(fh / SF)}/0/default.jpg"
            p = CACHE / f"l0_{hashlib.md5(u.encode()).hexdigest()}.jpg"
            try: self.mem[(tx, ty)] = np.asarray(Image.open(p).convert("L"), dtype=np.float32) if p.exists() else self.from_full(fx, fy, fw, fh)
            except Exception: self.mem[(tx, ty)] = None
        return self.mem[(tx, ty)]

    def from_full(self, fx, fy, fw, fh):
        """v2: a half-res tile that is not cached, built from the four full-res tiles under it when those are cached."""
        canvas = Image.new("L", (fw, fh))
        for oy in range(0, fh, TS):
            for ox in range(0, fw, TS):
                w, h = min(TS, self.FW - fx - ox), min(TS, self.FH - fy - oy)
                u = f"{self.base}/{fx + ox},{fy + oy},{w},{h}/{w},{h}/0/default.jpg"
                p = CACHE / f"l0_{hashlib.md5(u.encode()).hexdigest()}.jpg"
                if not p.exists(): return None
                canvas.paste(Image.open(p).convert("L"), (ox, oy))
        return np.asarray(canvas.resize((math.ceil(fw / SF), math.ceil(fh / SF)), Image.BOX), dtype=np.float32)

    def region(self, x0, y0, w, h):
        """Grey pixels of the region, or None if it leaves the image or any tile is not cached."""
        if x0 < 0 or y0 < 0 or x0 + w > self.W or y0 + h > self.H: return None
        out = np.empty((h, w), np.float32)
        for ty in range(y0 // TS * TS, y0 + h, TS):
            for tx in range(x0 // TS * TS, x0 + w, TS):
                t = self.tile(tx, ty)
                if t is None: return None
                ax, ay, bx, by = max(x0, tx), max(y0, ty), min(x0 + w, tx + t.shape[1]), min(y0 + h, ty + t.shape[0])
                out[ay - y0:by - y0, ax - x0:bx - x0] = t[ay - ty:by - ty, ax - tx:bx - tx]
        return out


def peaks(prof):
    """Dark peaks of a profile (darkness = 255 - grey), with their prominence."""
    # v2: a peak counts if it stands PROM above the lowest point within 6 px on both sides. v1 cut at 40% of the way from
    # paper to the 99th percentile, which dropped thin frame lines next to the thick graduated bar or dark map detail.
    base = np.median(prof); out = []
    for i in range(6, len(prof) - 6):
        if prof[i] >= prof[i - 1] and prof[i] > prof[i + 1]:
            h = prof[i] - max(prof[i - 6:i].min(), prof[i + 1:i + 7].min())
            if h >= PROM: out.append((i, float(h)))
    return out


def side_points(tl, a, b, horiz):
    """For one side from rough corner a to b: (s, offset, strength) peaks, s along the side, offset across it."""
    a, b = (a[0] / SF, a[1] / SF), (b[0] / SF, b[1] / SF)
    L = math.dist(a, b); pts, n, profs = [], 0, []
    for k in range(int(L * ENDS // STEP), int(L * (1 - ENDS) // STEP) + 1):
        t = k * STEP / L; x, y = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        if horiz:
            g = tl.region(int(x) - THICK // 2, int(y) - HALF, THICK, 2 * HALF + 1)
            prof = None if g is None else 255 - g.mean(1)
        else:
            g = tl.region(int(x) - HALF, int(y) - THICK // 2, 2 * HALF + 1, THICK)
            prof = None if g is None else 255 - g.mean(0)
        if prof is None: continue
        n += 1; profs.append((k * STEP * SF, prof))
        for i, s_ in peaks(prof):
            # sub-pixel centre, offset measured from the rough line through a and b at this point
            w = np.arange(i - 2, i + 3); v = prof[w] - prof[w].min() + 1e-6   # v2: weights above the local floor, not the median
            pts.append((k * STEP * SF, (float((w * v).sum() / v.sum()) - HALF) * SF, s_))
    return pts, n, profs


NEAR, FAR = 3, 10    # half-res px: the bands just inside and just outside a line that are compared


def sides_of(line, profs, inward):
    """Median darkness (over the side's sample points) of the band just inside and just outside the line, above paper."""
    inn, out = [], []
    for s, prof in profs:
        i = int(round(HALF + (line["c"] + line["m"] * (s - line["mid"])) / SF)); base = np.median(prof)
        for d, acc in ((inward, inn), (-inward, out)):
            a, b = sorted((i + d * NEAR, i + d * FAR)); seg = prof[max(a, 0):max(min(b + 1, len(prof)), 0)]
            if len(seg) >= 4: acc.append(seg.mean() - base)
    return (round(float(np.median(inn)), 1) if inn else None, round(float(np.median(out)), 1) if out else None)


def long_lines(pts, n):
    """Lines offset = c + m*s with |m| <= SLOPE supported at >= LONG of the n sample points. Greedy: best line, remove, repeat."""
    if n < 8 or not pts: return []
    P = np.array(pts); s, o = P[:, 0], P[:, 1]; S = s.max() if s.max() > 0 else 1.0
    lines, free = [], np.ones(len(P), bool)
    for _ in range(8):
        best = None
        if not free.any(): break
        for m in np.linspace(-SLOPE, SLOPE, 81):
            r = o[free] - m * (s[free] - S / 2); lo = np.floor(r.min()) - 3
            h = np.convolve(np.bincount(np.round(r - lo).astype(int)), np.ones(2 * int(TOL * SF) + 1), "same")
            i = int(h.argmax())
            if best is None or h[i] > best[0]: best = (h[i], m, i + lo)
        _, m, c = best
        sup = free & (np.abs(o - m * (s - S / 2) - c) <= TOL * SF)
        k = len(np.unique(s[sup]))
        if k < LONG * n: break
        A = np.c_[np.ones(sup.sum()), s[sup] - S / 2]; c, m = np.linalg.lstsq(A, o[sup], rcond=None)[0]
        sup = free & (np.abs(o - (c + m * (s - S / 2))) <= TOL * SF)
        lines.append({"c": float(c), "m": float(m), "mid": float(S / 2), "share": round(len(np.unique(s[sup])) / n, 3),
                      "ink": round(float(np.median(P[sup, 2])), 1)})
        free &= ~(np.abs(o - (c + m * (s - S / 2))) <= 3 * TOL * SF)
    return lines


def run_lines():
    G = json.load(open(CF / "folds/rough-corners.json")); res = {}
    for j, (sid, g) in enumerate(sorted(G.items())):
        tl, c = Tiles(sid), g["corners"]; res[sid] = {}
        for side, a, b in SIDES:
            pts, n, profs = side_points(tl, c[a], c[b], side in ("N", "S")); ls = long_lines(pts, n)
            for l in ls: l["inside"], l["outside"] = sides_of(l, profs, INWARD[side])
            res[sid][side] = {"a": c[a], "b": c[b], "n": n, "lines": ls}
        if j % 50 == 0: print(j, sid[:8], {k: len(v["lines"]) for k, v in res[sid].items()}, flush=True)
    (OUT / "lines.json").write_text(json.dumps(res))


def offset_at(sd, xy, horiz):
    """Signed offset of point xy from the rough side line, and its s position."""
    (ax, ay), (bx, by) = sd["a"], sd["b"]; L = math.dist(sd["a"], sd["b"])
    ux, uy = (bx - ax) / L, (by - ay) / L
    s = (xy[0] - ax) * ux + (xy[1] - ay) * uy
    # offset axis used in side_points: +y for horizontal sides, +x for vertical sides
    off = (xy[1] - (ay + s * uy)) if horiz else (xy[0] - (ax + s * ux))
    return s, off


def current():
    cur = {s: {c: v["px"] for c, v in r.items()} for s, r in json.load(open(T / "corners-refined-all-561.json")).items()}
    ed = {s: "2nd" for s in cur}
    for r in json.load(open(T / "corner-audit-325/model-v2/corners-all.json")):
        if r["ok"]: cur.setdefault(r["sid"], {})[r["c"]] = r["new"]; ed[r["sid"]] = "1st"
    return cur, ed


def run_look():
    from collections import Counter
    res = json.load(open(OUT / "lines.json")); cur, ed = current()
    tally = {e: Counter() for e in ("1st", "2nd")}; gaps = {e: [] for e in ("1st", "2nd")}
    for sid, sides in res.items():
        if sid not in cur: continue
        e = ed[sid]
        for side, a, b in SIDES:
            sd = sides[side]; horiz = side in ("N", "S")
            if a not in cur[sid] or b not in cur[sid]: tally[e]["no current"] += 1; continue
            if not sd["lines"]: tally[e]["no long line"] += 1; continue
            # current frame line on this side, as offsets at both of its corners
            hit = []
            for q in (cur[sid][a], cur[sid][b]):
                s, off = offset_at(sd, q, horiz); s -= 0
                hit.append((s, off))
            inn = INWARD[side]
            order = sorted(sd["lines"], key=lambda l: -inn * l["c"])     # innermost first
            def dist(l): return max(abs(l["c"] + l["m"] * (s - l["mid"]) - off) for s, off in hit)
            d = [dist(l) for l in order]; k = int(np.argmin(d))
            if d[k] > 4: tally[e][f"{len(order)} lines, none matches"] += 1; continue
            tally[e][f"{len(order)} lines, match #{k + 1} from inside"] += 1
            if len(order) > 1: gaps[e].append(round(abs(order[0]["c"] - order[1]["c"])))
    for e in ("2nd", "1st"):
        print(e, sum(tally[e].values()), "sides")
        for k, v in tally[e].most_common(): print(f"   {v:5d}  {k}")
        print("   gap innermost->next (px):", Counter(gaps[e]).most_common(12))


FEATS = ("rank", "nlines", "from_inner", "next_out", "next_in", "inside", "outside", "contrast", "ink", "share", "off_rough", "ed1")
MIN_P = 0.5
LABEL_PX = 8         # v2 (v1: 4): current corners scatter 2-3 px about the fitted line at the extrapolated ends


def features(sd, side, e):
    """One row per long line of a side (see docs/research/side-finder.md step 5). Offsets are measured inward."""
    inn = INWARD[side]; L = sorted(sd["lines"], key=lambda l: -inn * l["c"]); pos = [inn * l["c"] for l in L]
    rows = []
    for r, l in enumerate(L):
        out_ = [pos[r] - q for q in pos if q < pos[r]]; in_ = [q - pos[r] for q in pos if q > pos[r]]
        i, o = l["inside"] if l["inside"] is not None else 0.0, l["outside"] if l["outside"] is not None else 0.0
        rows.append([r, len(L), pos[0] - pos[r], min(out_, default=400), min(in_, default=400), i, o, i - o, l["ink"], l["share"],
                     pos[r], 1.0 if e == "1st" else 0.0])
    return L, rows


def point(sd, l, s, horiz):
    (ax, ay), (bx, by) = sd["a"], sd["b"]; Ln = math.dist(sd["a"], sd["b"]); ux, uy = (bx - ax) / Ln, (by - ay) / Ln
    off = l["c"] + l["m"] * (s - l["mid"])
    return (ax + s * ux, ay + s * uy + off) if horiz else (ax + s * ux + off, ay + s * uy)


def cross(sh, lh, sv, lv, q):
    """Where the chosen horizontal and vertical lines meet, by alternating projection from the rough corner q."""
    x, y = q
    for _ in range(30):
        for sd, l, hz in ((sh, lh, True), (sv, lv, False)):
            (ax, ay), (bx, by) = sd["a"], sd["b"]; Ln = math.dist(sd["a"], sd["b"]); ux, uy = (bx - ax) / Ln, (by - ay) / Ln
            px, py = point(sd, l, (x - ax) * ux + (y - ay) * uy, hz)
            if hz: y = py
            else: x = px
    return [x, y]


def run_score():
    from sklearn.ensemble import GradientBoostingClassifier
    res = json.load(open(OUT / "lines.json")); G = json.load(open(CF / "folds/rough-corners.json")); cur, ed = current()
    E = {s: "1st" for s in {r["sid"] for r in json.load(open(T / "corner-audit-325/audit.json"))}}
    E.update({s: "2nd" for s in json.load(open(T / "corners-refined-all-561.json"))})
    rows = []   # (sid, side, line index in sorted order, features, label)
    for sid, sides in res.items():
        for side, a, b in SIDES:
            sd = sides[side]; L, X = features(sd, side, E[sid]); hz = side in ("N", "S")
            ok = sid in cur and a in cur[sid] and b in cur[sid]
            hit = [offset_at(sd, cur[sid][q], hz) for q in (a, b)] if ok else None
            for j, (l, x) in enumerate(zip(L, X)):
                y = None if not ok else int(max(abs(l["c"] + l["m"] * (s_ - l["mid"]) - o) for s_, o in hit) <= LABEL_PX)
                rows.append((sid, side, j, x, y))
    prob = {}
    for k in range(5):
        tr = [r for r in rows if G[r[0]]["fold"] != k and r[4] is not None]; te = [r for r in rows if G[r[0]]["fold"] == k]
        m = GradientBoostingClassifier(random_state=0).fit(np.array([r[3] for r in tr]), np.array([r[4] for r in tr]))
        for r, p in zip(te, m.predict_proba(np.array([r[3] for r in te]))[:, 1]): prob[(r[0], r[1], r[2])] = float(p)
    out, tally = {}, {e: {"same": 0, "differs": 0, "declined": 0, "no current": 0} for e in ("2nd", "1st")}
    for sid, sides in res.items():
        pick = {}
        for side, a, b in SIDES:
            L, _ = features(sides[side], side, E[sid]); ps = [prob[(sid, side, j)] for j in range(len(L))]
            if ps and max(ps) >= MIN_P: pick[side] = L[int(np.argmax(ps))]
        corners = {}
        for c, h, v in (("NW", "N", "W"), ("NE", "N", "E"), ("SE", "S", "E"), ("SW", "S", "W")):
            corners[c] = cross(sides[h], pick[h], sides[v], pick[v], G[sid]["corners"][c]) if h in pick and v in pick else None
        out[sid] = {"edition": E[sid], "corners": corners}
        e = E[sid]
        if any(v is None for v in corners.values()): tally[e]["declined"] += 1
        elif sid not in cur or len(cur[sid]) < 4: tally[e]["no current"] += 1
        else:
            d = max(math.dist(corners[c], cur[sid][c]) for c in corners); out[sid]["max_px"] = round(d, 1)
            tally[e]["same" if d <= 12 else "differs"] += 1
    (OUT / "corners-side.json").write_text(json.dumps(out, indent=0))
    for e in ("2nd", "1st"): print(e, tally[e])


def run_fetch():
    """Fetch the half-res tiles that sides with too few samples need, from our R2 tile host only (cap 2,000 requests).
    Saved under the same cache name the level-0 reader uses, so later runs read them like any cached tile."""
    import requests
    res = json.load(open(OUT / "lines.json")); need = {}
    for sid, sides in res.items():
        tl = Tiles(sid)
        for side, a, b in SIDES:
            sd = sides[side]
            if sd["n"] >= 8: continue
            A, B = (sd["a"][0] / SF, sd["a"][1] / SF), (sd["b"][0] / SF, sd["b"][1] / SF); L = math.dist(A, B)
            for k in range(int(L * ENDS // STEP), int(L * (1 - ENDS) // STEP) + 1):
                t = k * STEP / L; x, y = A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])
                x0, y0, w, h = (int(x) - THICK // 2, int(y) - HALF, THICK, 2 * HALF + 1) if side in ("N", "S") else \
                               (int(x) - HALF, int(y) - THICK // 2, 2 * HALF + 1, THICK)
                for ty in range(max(y0, 0) // TS * TS, min(y0 + h, tl.H), TS):
                    for tx in range(max(x0, 0) // TS * TS, min(x0 + w, tl.W), TS):
                        if tl.tile(tx, ty) is None:
                            fx, fy = tx * SF, ty * SF; fw, fh = min(TS * SF, tl.FW - fx), min(TS * SF, tl.FH - fy)
                            need[f"{tl.base}/{fx},{fy},{fw},{fh}/{math.ceil(fw / SF)},{math.ceil(fh / SF)}/0/default.jpg"] = 1
    print("tiles to fetch", len(need)); assert len(need) <= 2000, "over the request cap"
    ok = bad = 0
    for u in need:
        r2 = "https://tiles.maparchive.vn/tiles/" + u[len("https://iiif.maparchive.vn/iiif/"):]
        try: resp = requests.get(r2, timeout=15, headers={"User-Agent": "vma-placement-check"})
        except Exception: bad += 1; continue
        if not resp.ok: bad += 1; continue
        p = CACHE / f"l0_{hashlib.md5(u.encode()).hexdigest()}.jpg"; tmp = p.with_name(p.name + ".part")
        Image.open(__import__("io").BytesIO(resp.content)).convert("RGB").save(tmp, format="JPEG", quality=90); tmp.replace(p); ok += 1
    print("fetched", ok, "failed", bad)


if __name__ == "__main__":
    {"lines": run_lines, "look": run_look, "score": run_score, "fetch": run_fetch}[sys.argv[1]]()
