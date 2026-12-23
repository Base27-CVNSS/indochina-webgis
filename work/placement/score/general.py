"""The one decision (vma_place/judge.py) against the special rules, on all 566 sheets, with planted errors (docs/research/general-structure.md).
Reads a replay folder; writes nothing.

    VMA_MAIN=... VMA_REPLAY_OUT=... PYTHONPATH=work/placement:work/placement/score TRAIN_PYTHON work/placement/score/general.py"""
import json, math, os
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import replay as RP
from vma_place import cut, joins, judge, modules, store
from vma_place import own_print
from vma_place.shape import HIGH, WIDE, height_over_width, sides
from vma_place.witnesses import WITNESSES

OUT, OLD = Path(os.environ["VMA_REPLAY_OUT"]), RP.RUN / "results"; rd = lambda p: json.loads(Path(p).read_text()); store.ROOT, store.UNDER = OUT, OLD
L = lambda ed, m, i: store.load(ed, m, i); IDS = {ed: modules.sheets(modules.edition(ed), None) for ed in ("1st", "2nd")}; LAST = {"1st": "own_print", "2nd": "second"}; NAME = rd(RP.REPO / "work/placement/inputs/sheet-names.json")["names"]


def gap(ga, gb):
    f = [np.linalg.lstsq(np.array([[*x["pixel"], 1] for x in p], float), np.array([x["lonlat"] for x in p]), rcond=None)[0] for p in (ga, gb)]
    P = np.array([[*x["pixel"], 1] for x in [*ga, *gb]], float); d = P @ f[0] - P @ f[1]; lat = math.radians(float((P @ f[0])[:, 1].mean()))
    return float(np.hypot(d[:, 0] * 111320 * math.cos(lat), d[:, 1] * 110574).max())


n, why, lost, won, far, gaps, src = Counter(), Counter(), [], [], [], [], Counter()
for ed in IDS:
    for i in IDS[ed]:
        a, b = L(ed, LAST[ed], i), L(ed, "verdict", i); was, now = bool(a["answer"]) and not a["declined"], not b["declined"]; n[ed, "now" if was else "stopped now", "placed" if now else "person"] += 1; k = L(ed, "type", i)["answer"]["type"]
        if now: src[" + ".join(sorted(b["answer"]["by"]))] += 1
        if was and now: g = gap(a["answer"]["gcps"], b["answer"]["gcps"]); gaps.append(g); (far.append((NAME[i], i[:8], round(g))) if g > 15 else None)
        if was and not now: lost.append((ed, k, NAME[i], i[:8], b["declined"]))
        if now and not was: won.append((ed, k, NAME[i], i[:8], b["answer"]["by"], a["declined"]))
total = sum(v for k, v in n.items() if k[2] == "placed"); print("PLACED", total, "of 566 (stop line 520; the special rules 529)"); print(dict(n)); print(f"same place: median {np.median(gaps):.1f} m, most {max(gaps):.1f} m; over 15 m: {far}"); print("two sources:", dict(src))
print("to a person now:", *lost, sep="\n   "); print("placed only by the one decision:", *won, sep="\n   ")

# --- without each witness: how many are placed, and does any claim pass that is not the sheet's place? ---
print("\nWITHOUT ONE WITNESS (from the saved answers)")
for out in [None, *WITNESSES]:
    ok = bad = 0
    for ed in IDS:
        for i in IDS[ed]:
            r = L(ed, "verdict", i)["answer"]
            if any(v["why"].startswith("none") for v in L(ed, "corners", i)["answer"].values()): continue
            good = [c for c in r["claims"] if not judge.weigh({w: {"agrees": True, "objects": False, "cannot tell": None}[v] for w, v in c["said"].items() if w != out})[1]]
            if len(good) == 1: ok += 1; bad += bool(r["frame"]) and not judge.same(good[0]["frame"], r["frame"])
    print(f"   {out or 'all heard':12}{ok:5} placed, {bad} elsewhere")

# --- planted errors: one source is wrong by one or two cells, all its witnesses with it ---
E = {ed: modules.edition(ed)["modules"] for ed in IDS}; at = defaultdict(list)
for i in IDS["2nd"]:
    r = L("2nd", "verdict", i)
    if not r["declined"] and joins.standard(f := r["answer"]["frame"]): at[f[0], f[2]].append(i)
cut.tools(); seen = {}


def edge(i, s):
    if (i, s) not in seen: seen[i, s] = joins.crossing(lambda c: cut.picture(i, c), L("2nd", "cut", i)["answer"]["cuts"], {c: v["px"] for c, v in L("2nd", "corners", i)["answer"].items()}, s)
    return seen[i, s]


T = defaultdict(Counter); show = []
for ed in IDS:
    g = {**E[ed]["all"]["verdict"], **E[ed]["edition"]["verdict"]}; judge.setup({**g, "witnesses": [w for w in g["witnesses"] if w != "ticks"]})
    from vma_place import grid
    judge.DATA["records"] = grid.load_cells(); names = g["witnesses"]
    for i in IDS[ed]:
        r = L(ed, "verdict", i)
        if r["declined"]: continue
        s = RP.Sheet(ed, i, "verdict", {**E[ed]}, IDS[ed]); e = judge.evidence(s, g); true = r["answer"]["frame"]; said = next(c for c in r["answer"]["claims"] if c["frame"] == true)["said"]; kind = L(ed, "type", i)["answer"]["type"]
        for dx in (-75, -37.5, 0, 37.5, 75):
            for dy in (-50, 0, 50):
                if not (dx or dy): continue
                f = [true[0] + dx, true[1] + dx, true[2] + dy, true[3] + dy]; w = {"edges": []}
                if ed == "2nd" and joins.standard(true):          # the neighbours look at the wrong cell, and at the true one
                    o = joins.judge(edge, {i: {"0": (true[0], true[2]), "1": (f[0], f[2])}}, at)[i]; w = {"edges": list(o.values())}
                shape = {k: v for k, v in said.items() if WITNESSES[k].sees == "frame"}; yes = lambda v: {"agrees": True, "objects": False, "cannot tell": None}[v]
                ev = {**e, **w}
                for plant in ("catalogue", "print"):
                    place_ = {"true": true, "wrong": f}; ok = {}
                    for which, fr in place_.items():
                        mine = which == ("wrong" if plant == "catalogue" else "true"); q = {}
                        for k in names:
                            if WITNESSES[k].sees == "frame": q[k] = yes(shape[k])
                            elif k == "catalogue": q[k] = None if not e["catalogue"] else mine
                            elif WITNESSES[k].reads == "the margin":          # whoever read something backs the print's cell and objects to the other
                                v = yes(said[k]); q[k] = None if v is None else ((not mine) if v else False)
                            elif k == "diagram": v = yes(said[k]); q[k] = None if v is None else (v if which == "true" else False)
                            else: q[k] = WITNESSES[k].ask(fr, ev)
                        ok[which] = not judge.weigh(q)[1]
                    res = "WRONG" if ok["wrong"] and not ok["true"] else "person" if ok["wrong"] == ok["true"] else "still right"; T[plant, "half" if abs(dx) == 37.5 and not dy else "cell"][res] += 1
                    if res == "WRONG": show.append((plant, ed, kind, NAME[i], dx, dy))
print("\nPLANTED: one source wrong, with every witness that reads it"); print(*((k, dict(v)) for k, v in sorted(T.items())), sep="\n"); print("wrong ones:", len(show), *show[:25], sep="\n   ")
w = Counter()          # one corner 60 px off, and the same corners unmoved, with each sheet's own settings
for ed in IDS:
    for i in IDS[ed]:
        r = L(ed, "verdict", i)
        if r["declined"]: continue
        q = {c: v["px"] for c, v in L(ed, "corners", i)["answer"].items()}; g = {**E[ed]["all"]["verdict"], **E[ed]["edition"]["verdict"]}; sh = L(ed, "scale", "series")["answer"]["shape"] if ed == "2nd" else g["pixel_shape"]
        ask = lambda c: judge.WITNESSES["shape"].ask(r["answer"]["frame"], {"corners": c, "cfg": g, "shape": sh}); w["unmoved", "passes" if ask(q) else "stopped"] += 1
        for c in q:
            for sx in (-42.4, 42.4):
                for sy in (-42.4, 42.4): w["moved", "missed" if ask({**q, c: [q[c][0] + sx, q[c][1] + sy]}) else "caught"] += 1
print("PLANTED CORNERS", dict(w))

# --- the old rules, given the same wrong print (print-first sheets) ---
CAT = rd(RP.REPO / "work/placement/inputs/catalogue-cells-1st.json")["cells"]; g = E["1st"]["all"]["own_print"]; n, odd = Counter(), []
new = {(a, dx, dy) for p, ed, _, a, dx, dy in show if p == "print" and ed == "1st"}
for i in IDS["1st"]:
    v, o = L("1st", "verdict", i), L("1st", "own_print", i); placed = bool(o["answer"]) and not o["declined"]
    if not placed and v["declined"]: continue
    t, order = (o["answer"]["frame"]["frame_km"], o["answer"]["frame"]["order"]) if placed else (v["answer"]["frame"], "axes")
    q = {c: x["px"] for c, x in L("1st", "corners", i)["answer"].items()}; _, _, l, r, *_ = sides(q); N = [(x["corner"], x["level"], x["km"]) for x in L("1st", "box_numbers", i)["answer"] if x["km"] is not None]
    for dx in (-75, -37.5, 0, 37.5, 75):
        for dy in (-50, 0, 50):
            if not (dx or dy): continue
            f = [t[0] + dx, t[1] + dx, t[2] + dy, t[3] + dy]
            a, _ = own_print.settle([(c, k, own_print.want((c, k, x), f, order)) for c, k, x in N], g["shape"] * (HIGH / WIDE) / height_over_width(q), (l + r) / 2 / g["px_per_km"], CAT.get(i), 2 if len(L("1st", "type", i)["answer"]["open"]) == 1 else 4)
            res = "person" if not a or not placed else "still right" if a["frame_km"] == t else "WRONG"; n[res] += 1
            if (NAME[i], dx, dy) in new and res != "WRONG": odd.append((NAME[i], dx, dy))
print("THE OLD RULES, whole print wrong, print-first sheets:", dict(n)); print("taken by the one decision, stopped by the old rules:", odd)
