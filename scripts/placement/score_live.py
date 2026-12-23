"""Score the live positions on the stored blind points and type the errors (rule: docs/research/score-live-2026-12-21.md).
Run after scripts/indochine100k/live_read_both.mjs: VMA_MAIN=... PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/score_live.py"""
import contextlib, csv, io, json, sys
from collections import Counter
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO / "docs/paper-placement/journal"))
with contextlib.redirect_stdout(io.StringIO()): import results_numbers as N
import numpy as np
A, W, live = N.A, REPO / "work/indochine-100k", N.rd(REPO / "work/indochine-100k/live-compare/live.json"); ann = {i: a for e in ("1st", "2nd") for i, a in live[e]["ann"].items() if i in N.edge}; FRAME = {"Plaine des Jarres (E)|1st"}; print("live read", live["read_at"], len(ann))

# is the site what we meant to load?
pk = REPO / "work/placement/publish-run-f"; same = lambda a, b: a["items"][0]["body"] == b["items"][0]["body"] and a["items"][0]["target"]["selector"] == b["items"][0]["target"]["selector"]; sent = {p.stem: N.rd(p) for k in ("auto", "help", "lines") for p in (pk / k).glob("*.json")}; print("sent", len(sent), "| live equals what was sent", sum(same(ann[i], a) for i, a in sent.items()), "| held", [N.name[i] for i in ann if i not in sent])

def score(folders):
    out, few = {}, Counter()
    for fo in folders:
        for s, v in N.rd(A.ROOT / fo / "points.json")["sheets"].items():
            if s not in ann or (fo != "blind-survey" and fo not in N.RND[N.ed[s]]): continue
            p = v["pairs"]; e = A.RT.bonne(A.B.warp(ann[s])(np.array([x["pixel"] for x in p], float))) - A.RT.bonne(np.array([[x["modern"][1], x["modern"][0]] for x in p], float)) if p else []
            out.setdefault(s, []).extend(e)
    return {s: np.array(v) for s, v in out.items() if len(v) > 1}, sum(len(v) < 2 for v in out.values())
Q, fq = score(N.fold); S, fs = score(("blind-survey",)); every = {**S, **Q}; err = lambda o: float(np.median(np.hypot(*o.T))); help_ = lambda s: s in N.how
def line(t, D):
    if D: s = N.stat(D); print(f"{t:34s} {s['sheets']:4d} sheets {s['points']:4d} points | median {s['median sheet error']} | over 600 {s['over 600']} | left over E,N {s['left over E, N']}")
print("\nRandom sheets; fewer than two points:", fq); line("all", Q)
for e in N.EDGES: line(e, {s: v for s, v in Q.items() if N.edge[s] == e})
line("placed with no person", {s: v for s, v in Q.items() if not help_(s)}); line("placed with help", {s: v for s, v in Q.items() if help_(s)}); line("random + survey", every)
P = {s: np.hypot(*(v - N.errors.__globals__["Q"][s]).T).max() for s, v in Q.items() if s in N.Q}; print("live v run f on the same points, largest difference m:", round(max(P.values()), 2), "on", len(P))
def kind(s, o):
    m = o.mean(0); d = np.hypot(*o.T); e = err(o)
    if np.hypot(*m) > 20000 and np.hypot(*(o - m).T).max() < 5000: return "wrong cell"
    if f"{N.name[s]}|{N.ed[s]}" in FRAME and s in sent: return "frame"
    if e <= 600: return "good" if e <= 300 else "fair"
    return "whole sheet shifted" if np.hypot(*(o - m).T).max() <= 300 else "part of the sheet" if d.min() <= 300 and d.max() > 600 else "mixed"
T = {s: kind(s, o) for s, o in every.items()}; print("\nTypes"); 
for t, D in (("random", Q), ("random + survey", every)): print(f"  {t}:", {k: {e: sum(T[s] == k and N.edge[s] == e for s in D) for e in N.EDGES if any(T[s] == k and N.edge[s] == e for s in D)} for k in ("wrong cell", "frame", "good", "fair", "whole sheet shifted", "part of the sheet", "mixed")})
river = lambda s: "no answer" if A.sweep.get(s, {}).get("off") is None else f"{A.sweep[s]['off']:.0f} m"
for s in sorted(every, key=lambda s: -err(every[s])):
    if err(every[s]) > 600: print(f"  {err(every[s]):6.0f} {N.name[s]:22s} {N.ed[s]} {N.edge[s]:6s} {N.how.get(s, 'no person'):13s} {'random' if s in Q else 'survey':7s} {T[s]:20s} river {river(s):10s} points", [f"{x:.0f},{y:.0f}" for x, y in every[s]])
far = [np.hypot(*p) for s, o in Q.items() if err(o) <= 600 for p in o if np.hypot(*p) > 600]; print("points over 600 m on sheets that pass:", len(far))
with (REPO / "docs/research/score-live-2026-12-21.tsv").open("w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(("sheet", "name", "edition", "edge", "how", "sample", "points", "error_m", "east_m", "north_m", "type", "river"))
    for i in sorted(N.edge, key=lambda i: (N.ed[i], N.name[i])): o = every.get(i); w.writerow((i, N.name[i], N.ed[i], N.edge[i], N.how.get(i, "no person"), "" if o is None else "random" if i in Q else "survey", 0 if o is None else len(o), *(("", "", "", "not measured") if o is None else (round(err(o)), *np.round(np.median(o, 0)).astype(int), T[i])), river(i)))
