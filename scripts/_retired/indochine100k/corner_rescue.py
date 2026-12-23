"""Try 2 of docs/research/corner-rescue.md: a declined corner is rescued from the side finder's candidate lines, chosen by the
parallelogram of the other three corners and the frozen S20 tick band.

Run from a checkout root with the system python3 (pyproj), e.g. cwd = vma-fresh-run/repo:
  VMA_REPO=$PWD VMA_MAIN=<main> python3 corner_rescue.py dev|test OUT.json
Inputs: work/indochine-100k/{corners-refined-all-561.json (the run's votes), grid-trial-561-refined.json, tick-frame-561.json,
tick-label-561/ticks.json}; sides/lines.json from vma-indochine (SIDES env); ticks.json of the stage (TICKS env)."""
import json, math, os, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "work/core")]
import grid_trial_561 as R
import tick_band_score as B
import side_finder as SF

W = Path("work/indochine-100k")
SIDES = Path(os.environ.get("SIDES", "work/indochine-100k/corner-finder/sides/lines.json"))
REFF = Path(os.environ.get("REFCORNERS", "work/indochine-100k/corners-refined-all-561.json"))
TICKS = Path(os.environ.get("TICKS", "~/Work/Projects/vma-fresh-run/main/work/indochine-100k/tick-frame-561/ticks.json"))
WIN = 250                                   # px: candidate lines within this perpendicular distance of the vote's guess
PAIR = {"NW": ("N", "W", "NE", "SW", "SE"), "NE": ("N", "E", "NW", "SE", "SW"),
        "SE": ("S", "E", "SW", "NE", "NW"), "SW": ("S", "W", "SE", "NW", "NE")}   # corner: (h side, v side, a, b, opposite) -> a + b - opposite
LIMIT = float(os.environ.get("RESCUE_LIMIT", "30"))      # px: farthest a candidate may sit from the parallelogram prediction

trial = json.loads((W / "grid-trial-561-refined.json").read_text())
NAMES = {s["sheet"]: s["name"] for s in trial["sheets"]}
VOTES = json.loads((W / "corners-refined-all-561.json").read_text())
CORN = {s: {c: v[c]["px"] for c in SF.INWARD} if False else {c: VOTES[s][c]["px"] for c in ("NW", "NE", "SE", "SW")} for s in VOTES}
(w0, h0), (w1, h1) = trial["scale_median_px"]
R.use_corners(CORN, w0, h0, w1, h1)
_BASE = R.G.sheet
LINES = json.loads(SIDES.read_text())
OT = json.loads(TICKS.read_text())
LT = json.loads((W / "tick-label-561/ticks.json").read_text()) if (W / "tick-label-561/ticks.json").exists() else {}


def candidates(sid, c, guess):
    hs, vs, *_ = PAIR[c]; L = LINES.get(sid)
    if not L or hs not in L or vs not in L: return []
    sh, sv = L[hs], L[vs]; out = []
    def near(sd, ls, horiz):
        res = []
        for l in ls:
            p = SF.point(sd, l, ((guess[0] - sd["a"][0]) * (sd["b"][0] - sd["a"][0]) + (guess[1] - sd["a"][1]) * (sd["b"][1] - sd["a"][1])) / math.dist(sd["a"], sd["b"]), horiz)
            if abs((p[1] - guess[1]) if horiz else (p[0] - guess[0])) <= WIN: res.append(l)
        return res
    for lh in near(sh, sh["lines"], True):
        for lv in near(sv, sv["lines"], False):
            out.append(SF.cross(sh, lh, sv, lv, guess))
    return out


def band(sid, corners):
    """S20 verdict of the placement these corners give: 'pass' if either tick finder passes the frozen band."""
    R.G.sheet = lambda i, b=_BASE: {**b(i), "corners": corners} if i == sid else b(i)
    try:
        f, rect, why, _ = R.placement(sid, NAMES[sid]); gap, nine, ll = R.warp_gap(f, corners)
    finally: R.G.sheet = _BASE
    g = [{"pixel": [float(v) for v in px], "lonlat": [float(a) for a in p]} for px, p in zip(nine, ll)]
    v = [B.verdict(B.medians(g, (T.get(sid) or {}).get("ticks") or [])) for T in (OT, LT)]
    return "pass" if "pass" in v else ("outside" if "outside" in v else "too few ticks")


def rescue(sid, c, others):
    """others: the three other corners (px). Returns (corner or None, why, n candidates)."""
    a, b, o = (others[k] for k in PAIR[c][2:])
    pred = np.array(a, float) + np.array(b, float) - np.array(o, float)
    cands = candidates(sid, c, [float(v) for v in pred])
    cands = sorted(((math.dist(q, pred), q) for q in cands), key=lambda t: t[0])
    cands = [t for t in cands if t[0] <= LIMIT]
    if not cands: return None, "no candidate within the limit", 0
    for d, q in cands:
        corners = {**others, c: [float(v) for v in q]}
        if band(sid, corners) == "pass": return q, f"parallelogram {d:.1f} px, band pass", len(cands)
    return None, "no candidate passes the band", len(cands)


def declined(sid): return [c for c in ("NW", "NE", "SE", "SW") if VOTES[sid][c]["why"].startswith("none")]


if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    ref = json.loads(REFF.read_text()); rows = []
    if mode == "dev":
        # placed sheets of the run (all four corners answered), one corner hidden at a time
        placed = [s for s in VOTES if not declined(s) and s in ref]
        import random; random.seed(20261220); random.shuffle(placed)
        for sid in placed[:int(os.environ.get("NDEV", "40"))]:
            for c in ("NW", "NE", "SE", "SW"):
                others = {k: CORN[sid][k] for k in CORN[sid] if k != c}
                tr = ref[sid][c]["px"]; hs, vs, a, b, o = PAIR[c]
                pred = np.array(others[a]) + np.array(others[b]) - np.array(others[o])
                cs = candidates(sid, c, [float(v) for v in pred])
                near = [q for q in cs if math.dist(q, tr) <= 12]
                rows.append({"sheet": sid, "c": c, "pred_err": round(math.dist(pred, tr), 1), "n_cands": len(cs), "true_among": bool(near),
                             "nearest_cand_to_pred_err": round(min((math.dist(q, tr) for q in sorted(cs, key=lambda q: math.dist(q, pred))[:1]), default=-1), 1)})
    else:
        for sid in sorted(VOTES):
            d = declined(sid)
            if not d: continue
            r = {"sheet": sid, "name": NAMES[sid], "declined": d}
            if len(d) != 1: r["result"] = "more than one corner declined: not touched"
            else:
                c = d[0]; others = {k: CORN[sid][k] for k in ("NW", "NE", "SE", "SW") if k != c}
                q, why, n = rescue(sid, c, others); r.update(corner=q, why=why, n_cands=n)
                if q is not None: r["err_px"] = round(math.dist(q, ref[sid][c]["px"]), 1) if sid in ref else None
            rows.append(r)
    Path(out).write_text(json.dumps(rows, indent=1)); print(len(rows), "rows ->", out)
