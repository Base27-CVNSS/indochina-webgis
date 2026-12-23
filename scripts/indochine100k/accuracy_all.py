"""Accuracy of every public sheet (plan: docs/research/accuracy-all.md). Local data only.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/accuracy_all.py"""
import csv, json
from collections import Counter
import numpy as np
import blind_mixed as M, fit_look as FL, click_referee as CR

B, RT, ROOT = M.B, M.RT, M.ROOT; L = FL.LIVE; size = CR.size
ref = json.loads((ROOT / "river-check/referee.json").read_text())["rows"]
wrong = {(r["sheet"], *r["click"]) for r in ref if size(r["click"]) > 600 and CR.verdict(r, r["click"]) == "wrong" and size(CR.answer(r)) <= 400}
opened = {(r["sheet"], *r["click"]) for r in json.loads((ROOT / "fit-look/draw.json").read_text())["spots"] if r["kind"] == "open"}
assert (len(wrong), len(opened)) == (11, 18)
DROP = {"as scored": set(), "without settled wrong": wrong, "without all doubted": wrong | opened}
lab = {r["sheet"]: r for r in csv.DictReader(open(ROOT / "river-check/labels-2nd.csv"))}
sweep = {r["sheet"]: r for r in json.loads((ROOT / "river-check/sweep.json").read_text())}
run1 = {v["sheet"]: v["how"] for v in json.loads((M.RUN / "indochine-100k-1st/routing.json").read_text())["placed"].values()}
# Doubted clicks were judged on the positions live before the 1st edition was rewritten (15 Dec, publish-325); match them there.
_before = ROOT / "publish-325/live-before.json"
KEY = json.loads(_before.read_text()) if _before.exists() else L
pub = {(ed, r["id"]): r["name"] for ed in ("1st", "2nd") for r in L[ed]["rows"] if r["status"] == "public"}

def group(ed, sid):
    if ed == "1st": return "not in run" if sid not in run1 else "machine" if run1[sid] == "automatic" else "typed or twin"
    l = lab[sid]; why = [w for w in l["why"].split("; ") if w and not w.startswith("measured")]
    return "warned" if l["label"] == "position warning" and why else "passed" if sweep[sid].get("off", 9e9) <= 300 and l["survey"] == "ground survey" else "rest"

def points(folders):
    out = {}
    for f in folders:
        for sid, v in json.loads((ROOT / f / "points.json").read_text())["sheets"].items():
            for ed in ("1st", "2nd"):
                if (ed, sid) not in pub: continue
                for p in v["pairs"]:
                    t = RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]; px = np.array([p["pixel"]], float)
                    e = RT.bonne(B.warp(L[ed]["ann"][sid])(px))[0] - t
                    k = RT.bonne(B.warp(KEY[ed]["ann"][sid])(px))[0] - t     # identity of a doubted click: its offset when it was judged
                    out.setdefault((ed, sid), []).append(((sid, *[round(float(x)) for x in k]), tuple(round(float(x)) for x in e)))
    return out

def wmed(v, w):
    o = np.argsort(v); c = np.cumsum(np.array(w)[o]); return float(np.array(v)[o][np.searchsorted(c, c[-1] / 2)])

def estimate(ed, P, drop, N):
    g = {}
    for (e, sid), ps in P.items():
        k = [size(e) for key, e in ps if key not in drop]
        if e == ed and len(k) >= 2 and group(ed, sid) in N: g.setdefault(group(ed, sid), []).append(float(np.median(k)))
    rng = np.random.default_rng(561); tot = sum(N[k] for k in g)
    def stat(d):
        v = np.concatenate([d[k] for k in d]); w = np.concatenate([np.full(len(d[k]), N[k] / len(d[k])) for k in d])
        return [wmed(v, w)] + [float(w[v > t].sum() / tot * 100) for t in (300, 600, 1000)]
    bs = np.array([stat({k: rng.choice(v, len(v)) for k, v in g.items()}) for _ in range(10000)]); q = np.percentile(bs, [2.5, 97.5], 0)
    r = {n: [round(a, 1), round(b, 1), round(c, 1)] for n, a, b, c in zip(("median_m", "over_300_pct", "over_600_pct", "over_1000_pct"), stat(g), *q)}
    return dict(sheets=sum(map(len, g.values())), **r, groups={k: dict(public=N[k], scored=len(v), median_m=round(float(np.median(v))), over_600=sum(x > 600 for x in v)) for k, v in g.items()})

def main():
    res = {}
    for ed, folders in (("2nd", ("blind-561", "blind-print")), ("1st", ("harm-test-325", "blind-print", "blind-mixed"))):
        N = Counter(group(ed, s) for e, s in pub if e == ed); P = points(folders); drawn = [s for e, s in P if e == ed]
        out = N.pop("not in run", 0)
        res[ed] = dict(public=sum(N.values()) + out, outside=out, groups=dict(N), versions={k: estimate(ed, P, d, N) for k, d in DROP.items()})
    A = points((*CR.FOLDERS, "blind-bend", "blind-targeted")); rows = []; riv = {}
    for (ed, sid), name in sorted(pub.items(), key=lambda x: (x[0][0], x[1])):
        c = [size(e) for key, e in A.get((ed, sid), [])]; k = [size(e) for key, e in A.get((ed, sid), []) if key not in wrong | opened]; off = sweep[sid].get("off")
        if off is not None: riv.setdefault(ed, []).append(off)
        rows.append(dict(edition=ed, sheet=sid, name=name, group=group(ed, sid), blind_points=len(c), blind_error_m=round(float(np.median(c))) if len(c) > 1 else "", doubted_points=len(c) - len(k), river_offset_m="" if off is None else off,
                         evidence="blind points" if len(c) > 1 else "river check" if off is not None else "river patches disagree or far" if lab.get(sid, {}).get("patch_rule") else "none"))
    with open("docs/research/accuracy-all.csv", "w", newline="") as f: w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    res["every_sheet"] = {ed: dict(Counter(r["evidence"] for r in rows if r["edition"] == ed)) for ed in ("1st", "2nd")}
    res["river"] = {ed: dict(answered=len(v), median_m=float(np.median(v)), p90_m=round(float(np.percentile(v, 90)))) for ed, v in riv.items()}
    (ROOT / "river-check/accuracy-all.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__": main()
