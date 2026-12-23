"""Corner pass CP1 by frame size, 2nd edition (docs/research/corner-pass-561.md).
Run from the main checkout root (the corner windows live there):
  python3 <this> dev     -> planted errors on 40 placed standard sheets (development only)
  python3 <this> test    -> the 15 sheets, scored once against the live masks
  python3 <this> run     -> W/corner-pass-561.json: fixed corners for every sheet the pass fixes (stage output)"""
import json, math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve(); sys.path.insert(0, str(HERE.parent))
TRACKED = HERE.parents[2] / "work/indochine-100k"
WIN = Path("work/indochine-100k/corner-refine-561")
REF = TRACKED / "corners-refined-all-561.json"
REFRUN = HERE.parents[2] / "work/placement/runs/indochine-100k/2026-12-16-corpus-o"
C4 = ("NW", "NE", "SE", "SW")
SIDES = {"N": ("NW", "NE"), "E": ("NE", "SE"), "S": ("SW", "SE"), "W": ("NW", "SW")}
INWARD = {"NW": (1, 1), "NE": (-1, 1), "SE": (-1, -1), "SW": (1, -1)}
T, R, NEAR, FAR, STRONG = 25, 25, 30, 230, 0.5
import os; SNAP = os.environ.get("CP_SNAP", "finder")    # dev: "finder" (frozen finder from the prediction) or "line" (strongest line)
SIZE = (4414.0, 5917.0)          # median frame (w, h) px of the 281 placed standard sheets (corner-pass-561.md)


def length(q, side):
    a, b = SIDES[side]; return math.dist(q[a], q[b])


def off_sides(q):
    return [s for s in SIDES if abs(length(q, s) - (SIZE[0] if s in "NS" else SIZE[1])) > T]


class Window:
    def __init__(self, sid, c):
        p = WIN / f"{sid}_{c}.png"
        self.ok = p.exists()
        if self.ok:
            self.x0, self.y0 = json.loads((WIN / f"{sid}_{c}.json").read_text())
            g = np.asarray(Image.open(p).convert("L"), float)
            self.dark = 255 - g; self.c = c; self.sid = sid

    def snap(self, X, Y):
        """The frozen corner finder (refine_corner_561.refine_one: frame line bordering the map colour, +-60 px), started
        at the prediction instead of the stored corner. None if the prediction is not well inside the window."""
        if not self.ok: return None
        if SNAP == "finder":
            import refine_corner_561 as F
            S = self.dark.shape[0]; cx, cy = X - self.x0, Y - self.y0
            if not (F.SEARCH + 3 <= cx < S - F.SEARCH - 3 and F.SEARCH + 3 <= cy < S - F.SEARCH - 3): return None
            keep = F.stored; F.stored = lambda sid, _c=self.c, _p=[X, Y], _k=keep: {**_k(sid), _c: _p}
            try: p, why = F.refine_one(self.sid, self.c)
            finally: F.stored = keep
            return None if "none" in why else list(map(float, p))
        cx, cy = X - self.x0, Y - self.y0; S = self.dark.shape[0]; sx, sy = INWARD[self.c]
        if not (R + 3 <= cx < S - R - 3 and R + 3 <= cy < S - R - 3): return None
        out = []
        for axis in ("h", "v"):
            if axis == "h":
                a, b = sorted((int(cx + sx * NEAR), int(cx + sx * FAR))); prof = self.dark[:, max(a, 0):min(b, S)].mean(1); c0 = cy
            else:
                a, b = sorted((int(cy + sy * NEAR), int(cy + sy * FAR))); prof = self.dark[max(a, 0):min(b, S), :].mean(0); c0 = cx
            base = np.median(prof); top = prof.max() - base
            k = [i for i in range(int(c0) - R, int(c0) + R + 1) if prof[i] >= prof[i - 1] and prof[i] >= prof[i + 1] and prof[i] - base >= STRONG * top]
            if not k: return None
            pk = max(k, key=lambda i: prof[i]); w = np.arange(pk - 3, pk + 4); v = np.clip(prof[w] - base, 0, None)
            out.append(float((w * v).sum() / v.sum()))
        return [self.x0 + out[1], self.y0 + out[0]]


def predict(q, side):
    """The other two corners from an anchor side, at right angles, median size."""
    a, b = (np.array(q[c], float) for c in SIDES[side]); u = (b - a) / np.linalg.norm(b - a)
    if side in "NS":
        n = np.array([-u[1], u[0]]) * (1 if side == "N" else -1)   # image y grows downward: N -> south is +perp
        d = SIZE[1]; other = {"N": ("SW", "SE"), "S": ("NW", "NE")}[side]
        return dict(zip(other, (a + n * d, b + n * d)))
    n = np.array([u[1], -u[0]]) * (1 if side == "W" else -1)       # W anchor runs NW->SW (down); east is +x
    d = SIZE[0]; other = {"W": ("NE", "SE"), "E": ("NW", "SW")}[side]
    return dict(zip(other, (a + n * d, b + n * d)))


def fix(sid, q, wins=None):
    """New corners, or (None, why)."""
    off = off_sides(q)
    if not off: return None, "no side off"
    wins = wins or {c: Window(sid, c) for c in C4}
    fixes = []
    for side in SIDES:
        if side in off: continue
        new = dict(q)
        for c, p in predict(q, side).items():
            s = wins[c].snap(*p)
            if s is None: break
            new[c] = s
        else:
            if not off_sides(new): fixes.append((side, new))
    if not fixes: return None, "no anchor gives a frame of the right size"
    a = fixes[0][1]
    if any(max(math.dist(a[c], f[c]) for c in C4) > 3 for _, f in fixes[1:]): return None, "anchors disagree"
    return a, "fixed from " + "+".join(s for s, _ in fixes)


def refined():
    d = json.loads(REF.read_text()); return {s: {c: v[c]["px"] for c in C4} for s, v in d.items()}


def dev():
    import grid_trial_561 as G
    Q = refined(); trial = {s["sheet"]: s for s in json.loads((TRACKED / "grid-trial-561-refined.json").read_text())["sheets"]}
    r = json.loads((REFRUN / "indochine-100k-2nd/routing.json").read_text())
    pool = sorted(v["sheet"] for v in r["placed"].values() if trial.get(v["sheet"], {}).get("rule") == "standard cell" and not off_sides(Q[v["sheet"]]))
    rnd = random.Random(20261216); pick = rnd.sample(pool, 40); res = []
    for i, s in enumerate(pick):
        d = 170 if i < 20 else 60; side = rnd.choice("NESW"); q = {c: list(Q[s][c]) for c in C4}
        for c in SIDES[side]:
            if side == "N": q[c][1] -= d
            if side == "S": q[c][1] += d
            if side == "W": q[c][0] -= d
            if side == "E": q[c][0] += d
        new, why = fix(s, q)
        err = None if new is None else max(math.dist(new[c], Q[s][c]) for c in C4)
        res.append((d, side, why, err)); print(f"{s[:8]} plant {d:3d} {side}  {why:42s} {'' if err is None else f'max err {err:.1f} px'}")
    for d in (170, 60):
        x = [e for dd, _, _, e in res if dd == d]
        print(d, "px planted:", sum(e is not None and e <= 3 for e in x), "recovered,", sum(e is not None and e > 3 for e in x), "wrong,", sum(e is None for e in x), "declined of", len(x))



TEST = ["Ha-Lang (W)", "Kompong-Cham (W)", "Lang Son (E)", "Pa-Kha (E)", "Pa-Kha (W)", "Paksane (W)", "Phsar Oudong (E)",
        "Phsar Oudong (W)", "Phu Diên Châu (E)", "Quan-Ba (E)", "Sam-Neua (E)", "Savannakhet", "Svay-Rieng (E)", "Thanh-Ba (W)",
        "Vang Vieng (W)"]


def test():
    import re, urllib.request
    L = json.loads((TRACKED / "live-compare/live.json").read_text())["2nd"]["rows"]; Q = refined(); out = []
    for n in TEST:
        row = next(r for r in L if r["name"] == n); s = row["id"]
        try: a = json.load(urllib.request.urlopen(urllib.request.Request(row["annotation_url"], headers={"User-Agent": "vma-placement-check"})))
        except Exception as e: print(f"{n:20s} unscored: no live mask ({e})"); out.append(dict(sheet=s, name=n, verdict="unscored")); continue
        mask = [tuple(map(float, p.split(","))) for p in re.search(r'points="([^"]+)"', a["items"][0]["target"]["selector"]["value"])[1].split()]
        new, why = fix(s, Q[s])
        err = None if new is None else {c: round(min(math.dist(new[c], m) for m in mask), 1) for c in C4}
        before = {c: round(min(math.dist(Q[s][c], m) for m in mask), 1) for c in C4}
        v = "declined" if new is None else "RIGHT" if max(err.values()) <= 6 else "WRONG"
        out.append(dict(sheet=s, name=n, why=why, before=before, after=err, verdict=v, mask_points=len(mask), live_updated=row["updated_at"]))
        print(f"{n:20s} {v:8s} {why:42s} before {max(before.values()):6.0f} px  after {'' if err is None else max(err.values())}")
    k = [o["verdict"] for o in out]; ok = k.count("RIGHT") >= 8 and "WRONG" not in k
    print("right", k.count("RIGHT"), "wrong", k.count("WRONG"), "declined", k.count("declined"), "->", "PASS" if ok else "FAIL")
    (TRACKED / "corner-pass-561-test.json").write_text(json.dumps(dict(rows=out, passed=ok), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
