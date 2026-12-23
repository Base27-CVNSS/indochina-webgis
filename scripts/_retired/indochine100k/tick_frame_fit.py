"""Frame from the printed ticks, 2nd edition (rule: docs/research/tick-frame-fit.md).

  locate: VMA_TILES_R2=1 <venv python> tick_frame_fit.py locate OUT.json id [id ...]
          (cwd = a checkout whose work/indochine-100k/<id>.json corners say where to search; resumable)
  fit:    python3 tick_frame_fit.py fit TICKS.json REF_ROUTING.json FRESH_ROUTING.json TRIAL.json OUT.json
"""
import itertools, json, math, sys
from pathlib import Path
import numpy as np

G, PARIS = 0.9, 2.337229166666667
SHIFT_E, SHIFT_N = 514.0, -27.0          # profile indochine-100k-2nd shift_m
TOL_M, MIN_IN = 150.0, 3
MOVED = {"Tang Phloch (E)", "Tang Phloch (W)", "Plei Ku (W)", "Ron (E)", "Mu Gia (E)", "Mu Gia (W)", "Pak Hin Boun (E)",
         "Pak Hin Boun (W)", "Mahaxay (E)", "Mahaxay (W)", "Ban-Poung (E)"}


def locate(out, ids):
    sys.argv = [sys.argv[0]]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import tick_position_check as C
    done = json.loads(Path(out).read_text()) if Path(out).exists() else {}
    for n, mid in enumerate(ids, 1):
        if mid in done: continue
        try:
            done[mid] = {"ticks": C.ticks_of(mid)}
        except Exception as e:
            done[mid] = {"error": f"{type(e).__name__}: {e}"}
        if n % 10 == 0 or n == len(ids):
            Path(out).write_text(json.dumps(done))
            print(f"{n}/{len(ids)} hosts {dict(C.H['HOSTS'])}", flush=True)
    Path(out).write_text(json.dumps(done))


def m_per_grade(axis, lat):
    return G * (111320 * math.cos(math.radians(lat)) if axis == "longitude" else 110540)


def ransac(ticks, axis, lat0):
    """grade = a x + b y + c over the ticks of one axis; inliers within TOL_M; needs MIN_IN from both sides."""
    t = [x for x in ticks if x["axis"] == axis]
    if len(t) < MIN_IN: return None
    P = np.array([[x["pixel"][0], x["pixel"][1], 1.0] for x in t]); v = np.array([x["target"] for x in t])
    tol = TOL_M / m_per_grade(axis, lat0)
    best = None
    for k in (3,):
        for idx in itertools.combinations(range(len(t)), k):
            sol = np.linalg.lstsq(P[list(idx)], v[list(idx)], rcond=None)[0]
            inl = np.abs(P @ sol - v) <= tol
            if best is None or inl.sum() > best.sum(): best = inl
    if best is None or best.sum() < MIN_IN: return None
    sides = {t[i]["side"] for i in np.flatnonzero(best)}
    if len(sides) < 2: return None
    sol = np.linalg.lstsq(P[best], v[best], rcond=None)[0]
    inl = np.abs(P @ sol - v) <= tol                     # refit once on all inliers
    if inl.sum() < MIN_IN or len({t[i]["side"] for i in np.flatnonzero(inl)}) < 2: return None
    sol = np.linalg.lstsq(P[inl], v[inl], rcond=None)[0]
    return sol, int(inl.sum()), len(t)


def to_lonlat(lon_sol, lat_sol, px):
    q = np.array([px[0], px[1], 1.0])
    lat = float(q @ lat_sol) * G
    lon = float(q @ lon_sol) * G + PARIS
    lon += SHIFT_E / (111320 * math.cos(math.radians(lat))); lat += SHIFT_N / 110540
    return lon, lat


def affine(gcps):
    X = np.array([[g["pixel"][0], g["pixel"][1], 1] for g in gcps]); return np.linalg.lstsq(X, np.array([g["lonlat"] for g in gcps]), rcond=None)[0]


def dist_m(a, b):
    return math.hypot((a[0] - b[0]) * 111320 * math.cos(math.radians(a[1])), (a[1] - b[1]) * 110540)


def fit(ticks_f, ref_f, fresh_f, trial_f, out_f):
    T = json.loads(Path(ticks_f).read_text())
    ref = {v["sheet"]: (k, v["gcps"]) for k, v in json.loads(Path(ref_f).read_text())["placed"].items()}
    fr = {v["sheet"]: (k, v["gcps"]) for k, v in json.loads(Path(fresh_f).read_text())["placed"].items()}
    trial = {s["sheet"]: s for s in json.loads(Path(trial_f).read_text())["sheets"]}
    rows, cnt = {}, {"sheets": len(trial), "tick_frame": 0, "ref_placed_with_frame": 0, "agree": 0, "moved": {}}
    for sid, s in trial.items():
        t = (T.get(sid) or {}).get("ticks") or []
        name = s["name"]
        lt = [x["target"] for x in t if x["axis"] == "latitude"]
        lat0 = (sum(lt) / len(lt) * G) if lt else 15.0
        lo = ransac(t, "longitude", lat0); la = ransac(t, "latitude", lat0)
        r = {"name": name, "ticks": len(t), "lon": None if lo is None else lo[1:], "lat": None if la is None else la[1:]}
        if lo and la:
            cnt["tick_frame"] += 1
            corners = s["corners"]
            tf = {c: to_lonlat(lo[0], la[0], corners[c]) for c in corners}
            r["frame"] = tf
            for tag, P in (("ref", ref), ("fresh", fr)):
                if sid in P:
                    M = affine(P[sid][1])
                    r[f"{tag}_max_m"] = round(max(dist_m(tf[c], tuple(np.array([*corners[c], 1]) @ M)) for c in corners), 1)
            if name in MOVED:
                cnt["moved"][name] = {k: r.get(k) for k in ("ref_max_m", "fresh_max_m")}
            elif sid in ref:
                cnt["ref_placed_with_frame"] += 1
                cnt["agree"] += r["ref_max_m"] <= TOL_M
        rows[sid] = r
    cnt["coverage"] = round(cnt["tick_frame"] / cnt["sheets"], 3)
    cnt["agreement"] = round(cnt["agree"] / max(1, cnt["ref_placed_with_frame"]), 3)
    Path(out_f).write_text(json.dumps({"summary": cnt, "rows": rows}, indent=1))
    print(json.dumps(cnt, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "locate": locate(sys.argv[2], sys.argv[3:])
    else: fit(*sys.argv[2:7])
