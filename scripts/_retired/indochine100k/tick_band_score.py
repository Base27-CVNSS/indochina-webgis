"""Score tick_position_check output against the frozen band (docs/research/tick-frame-check.md).
python3 tick_band_score.py TICKS.json ROUTING_A ROUTING_B [--fixed]   (prints one line per sheet + counts)"""
import json, math, sys, collections
import numpy as np
G, PA = 0.9, 2.337229166666667
CL, HL, CT, HT = 521.0, 150.0, -33.0, 150.0


def gcps(f):
    return {v["sheet"]: (k, v["gcps"]) for k, v in json.load(open(f))["placed"].items() if "gcps" in v}


def medians(g, ticks):
    X = np.array([[q["pixel"][0], q["pixel"][1], 1] for q in g]); M = np.linalg.lstsq(X, np.array([q["lonlat"] for q in g]), rcond=None)[0]
    lo, la = [], []
    for x in ticks:
        lon, lat = np.array([*x["pixel"], 1]) @ M
        if x["axis"] == "longitude": lo.append(((lon - PA) / G - x["target"]) * G * 111320 * math.cos(math.radians(lat)))
        else: la.append((lat / G - x["target"]) * G * 110540)
    return (float(np.median(lo)) if len(lo) >= 2 else None, float(np.median(la)) if len(la) >= 2 else None)


def verdict(m):
    a, b = m
    if a is None or b is None: return "too few ticks"
    return "pass" if abs(a - CL) <= HL and abs(b - CT) <= HT else "outside"


def keep(t, fixed):
    return not fixed or not (t.get("r1_corner") or t.get("r2_ambiguous"))


if __name__ == "__main__":
    T, A, B = json.load(open(sys.argv[1])), gcps(sys.argv[2]), gcps(sys.argv[3])
    fixed = "--fixed" in sys.argv
    only = None
    if "--ids" in sys.argv: only = set(open(sys.argv[sys.argv.index("--ids") + 1]).read().split())
    cnt = collections.Counter()
    for sid, v in T.items():
        if "ticks" not in v or (only and sid not in only): continue
        t = [x for x in v["ticks"] if keep(x, fixed)]
        va = verdict(medians(A[sid][1], t)) if sid in A else "-"
        vb = verdict(medians(B[sid][1], t)) if sid in B else "-"
        cnt[("a", va)] += 1; cnt[("b", vb)] += 1
        print(f"{A.get(sid, B.get(sid, ('?',)))[0][:24]:24} ticks {len(t):2}/{len(v['ticks']):2}  ref {va:14} fresh {vb}")
    print(dict(cnt))
