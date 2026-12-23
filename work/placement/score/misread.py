"""Tests A and A2 of docs/research/print-checks-2026-12-21.md: one corner number made 1 km wrong, or one of its digits taken for another, the old rule against the new. Saved answers of run f.

    VMA_MAIN=... PYTHONPATH=work/placement TRAIN_PYTHON work/placement/score/misread.py 1st|2nd PART/OF       (parts can run side by side)"""
import csv, json, os, sys
from collections import Counter
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; RUN = REPO / "work/placement/runs/modules-2026-12-21-f"; under = Path((RUN / "under.txt").read_text().strip())
os.environ.update(VMA_RESULTS=str(RUN / "results"), VMA_RESULTS_UNDER=str(under), VMA_TYPES=str(RUN / "types.json"))
from vma_place import judge, modules, store
rd = lambda p: json.loads(Path(p).read_text()); store.state = lambda *a: ("done", ""); again = RUN / "second-look"
ed, (part, of) = sys.argv[1], map(int, sys.argv[2].split("/")); rows = [r for r in csv.DictReader((RUN / "sheets.tsv").open(), delimiter="\t") if r["edition"] == ed]; ids = [r["sheet"] for r in rows]
NAME = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]


class Saved:      # a sheet with the answers run f had for it
    def __init__(s, i, g): s.id, s.edition, s.settings = i, ed, g
    def get(s, m, _=None):
        p = next(p for b in (again, RUN / "results", under) if (p := b / ed / m / f"{s.id}.json").exists()) if _ is None else None
        if p is None: return SERIES(m)
        return rd(p)


def SERIES(m):    # a step with one answer for the whole list
    p = next(p for b in (RUN / "results", under) for p in (b / ed / m).glob("*.json")); return rd(p) if len(list(p.parent.glob("*.json"))) == 1 else rd(p.parent / "series.json")


E = modules.edition(ed)["modules"]; t = rd(RUN / "types.json")["all"]["verdict"]; mine = rd(REPO / "work/placement/vma_place/profiles" / f"{ed}.json")["modules"]["verdict"]
NEW = {**t, **mine, "line_km": [0.3, 2.5]}; OLD = {k: v for k, v in NEW.items() if k != "line_km"}; judge.setup(NEW); T, show = Counter(), []


LIKE = ["06", "08", "17", "27", "38", "56", "35", "68", "89", "49", "09"]      # digits taken for one another
def digits(v):
    t = f"{v:g}"; return [float(t[:k] + (p[1] if ch == p[0] else p[0]) + t[k + 1:]) for k, ch in enumerate(t) for p in LIKE if ch in p]


def decide(s, e, g, numbers):
    c, C, why = judge.decide(e := {**e, "cfg": g, "numbers": numbers}, judge.claims(s, e, g), g["witnesses"]); return (c["frame"] if c else None), why


for r in rows[part::of]:
    i = r["sheet"]
    if r["decision"] != "placed": continue
    s = Saved(i, NEW); was = s.get("verdict")["answer"]["frame"]; e = judge.evidence(s, NEW)
    if "neighbours" in NEW["witnesses"]: e["edges"] = s.get("edges", "series")["answer"].get(i, [])
    n = e["numbers"]
    for k, g in (("old", OLD), ("new", NEW)):
        f, why = decide(s, e, g, n); T["as read", k, "same" if not why and max(abs(a - b) for a, b in zip(f, was)) < 1e-6 else "CHANGED"] += 1
        if why or f != was: show.append(("as read", k, NAME[i], was, f, why))
    if r["edge_checked"] != "double" or len(n) < 4: continue
    T["sheets planted"] += 1
    for j, (c, level, v) in enumerate(n):
        for kind, bad in [("1 km", v - 1), ("1 km", v + 1), *(("digit", x) for x in digits(v))]:
            m = [*n]; m[j] = (c, level, bad)
            for k, g in (("old", OLD), ("new", NEW)):
                f, why = decide(s, e, g, m); res = "to a person" if why else "right" if max(abs(a - b) for a, b in zip(f, was)) <= .5 else "WRONG"; T[kind, k, res] += 1
                if res == "WRONG" and k == "new": show.append((kind, NAME[i], m[j], was, f))
print(json.dumps({" | ".join(k) if isinstance(k, tuple) else k: v for k, v in sorted(T.items(), key=str)}, indent=1)); [print(x) for x in show]
