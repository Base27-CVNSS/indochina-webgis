"""Planted errors on every sheet a run placed: a wrong cell in the catalogue or in the print, a corner moved 60 px, a frame of the wrong size.
From the saved answers: the witnesses that read the wrong source are made wrong together (as in score/general.py, with the run's own layers).

    VMA_MAIN=... VMA_REPLAY_RUN=RUN PYTHONPATH=work/placement:work/placement/score TRAIN_PYTHON work/placement/score/planted.py OUT.json"""
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path
import replay as RP
from vma_place import cut, grid, joins, judge, modules, store
from vma_place.witnesses import WITNESSES

RUN = RP.RUN; under = RUN / "under.txt"
LAYERS = [RUN / "second-look", RUN / "results"] + ([Path(under.read_text().strip())] if under.exists() else [])
def load(ed, m, i): return next((json.loads(p.read_text()) for b in LAYERS if (p := b / ed / m / f"{i}.json").exists()), None)
store.load = load
IDS = {ed: modules.sheets(modules.edition(ed), None) for ed in ("1st", "2nd")}; E = {ed: modules.edition(ed)["modules"] for ed in IDS}
R = {r["sheet"]: r for r in csv.DictReader((RUN / "sheets.tsv").open(), delimiter="\t")}; NAME = json.loads((RP.REPO / "work/placement/inputs/sheet-names.json").read_text())["names"]
placed = [(ed, i) for ed in IDS for i in IDS[ed] if not load(ed, "verdict", i)["declined"]]; assert all(R[i]["decision"] == "placed" for _, i in placed) and len(placed) == sum(r["decision"] == "placed" for r in R.values())
yes = {"agrees": True, "objects": False, "cannot tell": None}; cut.tools(); seen = {}; at = defaultdict(list)
for ed, i in placed:
    if ed == "2nd" and joins.standard(f := load(ed, "verdict", i)["answer"]["frame"]): at[f[0], f[2]].append(i)

def edge(i, s):
    if (i, s) not in seen: seen[i, s] = joins.crossing(lambda c: cut.picture(i, c), load("2nd", "cut", i)["answer"]["cuts"], {c: v["px"] for c, v in load("2nd", "corners", i)["answer"].items()}, s)
    return seen[i, s]

T, took, corners, size = defaultdict(Counter), [], defaultdict(Counter), defaultdict(Counter); setup = None
for ed, i in placed:
    g = {**E[ed]["all"]["verdict"], **E[ed]["edition"]["verdict"]}
    if setup != ed: judge.setup({**g, "witnesses": [w for w in g["witnesses"] if w != "ticks"]}); judge.DATA["records"] = grid.load_cells(); setup = ed
    r = load(ed, "verdict", i); true = r["answer"]["frame"]; said = next(c for c in r["answer"]["claims"] if c["frame"] == true)["said"]; kind = R[i]["edge_checked"]
    e = judge.evidence(RP.Sheet(ed, i, "verdict", E[ed], IDS[ed]), g); q = e["corners"]
    assert not judge.weigh({w: yes[v] for w, v in said.items()})[1], NAME[i]
    for dx in (-75, -37.5, 0, 37.5, 75):
        for dy in (-50, 0, 50):
            if not (dx or dy): continue
            f = [true[0] + dx, true[1] + dx, true[2] + dy, true[3] + dy]; ev = {**e, "edges": []}
            if ed == "2nd" and joins.standard(true): ev["edges"] = list(joins.judge(edge, {i: {"0": (true[0], true[2]), "1": (f[0], f[2])}}, at)[i].values())
            for plant in ("catalogue", "print"):
                ok = {}
                for which, fr in (("true", true), ("wrong", f)):
                    mine = which == ("wrong" if plant == "catalogue" else "true"); s = {}
                    for k in g["witnesses"]:
                        v = yes[said[k]]
                        if WITNESSES[k].sees == "frame": s[k] = v
                        elif k == "catalogue": s[k] = mine if e["catalogue"] else None
                        elif WITNESSES[k].reads == "the margin": s[k] = None if v is None else (not mine) == v and v      # whoever read something backs the print's cell and objects to the other
                        elif k == "diagram": s[k] = None if v is None else v if which == "true" else False
                        else: s[k] = WITNESSES[k].ask(fr, ev)
                    ok[which] = not judge.weigh(s)[1]
                res = "taken" if ok["wrong"] and not ok["true"] else "to a person" if ok["wrong"] == ok["true"] else "right cell kept"; T[plant, kind][res] += 1
                if res == "taken": took.append((plant, kind, NAME[i], dx, dy))
    ask = lambda c, fr=true: (WITNESSES["shape"].ask(fr, {**e, "corners": c}), WITNESSES["scale"].ask(fr, {**e, "corners": c}))
    corners[kind]["unmoved, stopped"] += False in ask(q)
    for c in q:
        for sx in (-42.4, 42.4):
            for sy in (-42.4, 42.4): corners[kind]["moved"] += 1; corners[kind]["caught"] += ask({**q, c: [q[c][0] + sx, q[c][1] + sy]})[0] is False
    for sx, sy in ((2, 1), (.5, 1), (1, 2), (1, .5), (2, 2)):
        a = ask(q, [true[0], true[0] + (true[1] - true[0]) * sx, true[2], true[2] + (true[3] - true[2]) * sy]); size[kind]["tries"] += 1; size[kind]["caught"] += False in a; size[kind]["caught by scale"] += a[1] is False
out = {"run": RUN.name, "sheets": dict(Counter(R[i]["edge_checked"] for _, i in placed)), "cells": {f"{p}, {k}": dict(v) for (p, k), v in sorted(T.items())}, "taken": took, "sheets that take one": len({(k, n) for _, k, n, *_ in took}), "corners 60 px": {k: dict(v) for k, v in corners.items()}, "wrong size": {k: dict(v) for k, v in size.items()}}
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(json.dumps(out, indent=1, ensure_ascii=False))
