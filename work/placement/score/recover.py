"""Did the rules of docs/research/recover-62.md meet their marks? Reads the clean run and a replay folder (VMA_REPLAY_OUT); writes nothing.

    VMA_MAIN=... VMA_REPLAY_OUT=... PYTHONPATH=work/placement:work/placement/score python3 work/placement/score/recover.py score
    the same with the reading network's python:                                                                          ... ticks"""
import json, math, os, sys
from collections import Counter
from pathlib import Path
import numpy as np
import replay as RP
from vma_place import modules, record, store
from vma_place.shape import sides, uneven

OLD, NEW = RP.RUN / "results", Path(os.environ["VMA_REPLAY_OUT"]); rd = lambda p: json.loads(p.read_text())
old = lambda ed, m, i: rd(OLD / ed / m / f"{i}.json")
new = lambda ed, m, i: rd(p) if (p := NEW / ed / m / f"{i}.json").exists() else old(ed, m, i)
IDS = {ed: modules.sheets(modules.edition(ed), None) for ed in ("1st", "2nd")}; WAS = {"1st": "own_print", "2nd": "decide"}
EDGE = {i: v["edge"] for i, v in rd(RP.REPO / "work/placement/inputs/edge-checked.json")["sheets"].items()}
placed = lambda r: bool(r["answer"]) and not r["declined"]


def gap(ga, gb):
    """largest distance in m between two placements, at the corners of both"""
    f = [np.linalg.lstsq(np.array([[*x["pixel"], 1] for x in p], float), np.array([x["lonlat"] for x in p]), rcond=None)[0] for p in (ga, gb)]
    P = np.array([[*x["pixel"], 1] for x in [*ga, *gb]], float); d = P @ f[0] - P @ f[1]; lat = math.radians(float((P @ f[0])[:, 1].mean()))
    return float(np.hypot(d[:, 0] * 111320 * math.cos(lat), d[:, 1] * 110574).max())


def reference():
    """{sheet: distance in m of the new answer from the reference}, as in own_print.py and deviation.py"""
    from old_runner import route_325 as R
    runs = RP.REPO / "work/placement/runs/indochine-100k/2026-12-16-corpus-o"; out = {}
    for v in rd(runs / "indochine-100k-2nd/routing.json")["placed"].values():
        if v["sheet"] in GOT: out[v["sheet"]] = gap(GOT[v["sheet"]]["answer"]["gcps"], v["gcps"])
    rows = {v["sheet"]: v for v in rd(runs / "indochine-100k-1st/routing.json")["rows"].values()}; A = R.sheets(); FIX = rd(RP.REPO / "work/placement/inputs/reference-corner-fixes.json")["sheets"]
    C = lambda f: {"NW": (f[0], f[3]), "NE": (f[1], f[3]), "SE": (f[1], f[2]), "SW": (f[0], f[2])}; m = lambda f, c: tuple(1000 * v for v in C(f)[c])
    for i in IDS["1st"]:
        if i not in GOT: continue
        at = {c: v["new"] for c, v in A[i]["audit"].items() if v.get("ok") and v.get("new")} | {c: v["click"] for c, v in FIX.get(i, {}).items()}; g = (rows[i].get("frame") or {}).get("km")
        if not g or len(at) < 2: continue
        q = {c: v["px"] for c, v in new("1st", "corners", i)["answer"].items()}; f = GOT[i]["answer"]["frame"]["frame_km"]; P = list(q.values()); k = sorted(at)
        out[i] = float(np.hypot(*(R.fit(P, [m(f, c) for c in q])(P) - R.fit([at[c] for c in k], [m(g, c) for c in k])(P)).T).max())
    return out


if sys.argv[1] == "ticks":          # the ticks at the 8 neighbours of each cell that the print names
    from vma_place import second
    store.ROOT, store.UNDER = NEW, OLD; S = modules.edition("2nd")["modules"]; second.setup(S["all"].get("second", {})); n = c = 0
    for i in IDS["2nd"]:
        said = old("2nd", "check", i)["answer"]["printed_cell"]; cell = second.decide.CELLS[i]
        if not said or max(abs(said[0] - cell["x_left"]), abs(said[1] - cell["y_bottom"])) < 1: continue
        s = RP.Sheet("2nd", i, "second", S, IDS["2nd"]); no = second.at_cell(s, said)[1]; print(i[:8], cell["name"], "at the print's cell:", no or "passes")
        for dx in (-37.5, 0, 37.5):
            for dy in (-50, 0, 50):
                if dx or dy: n += 1; no = second.at_cell(s, [said[0] + dx, said[1] + dy])[1]; bad = not any(w.startswith("S20") for w in no); c += bad; (print("   PASSES at", dx, dy) if bad else None)
    print(f"PLANTED CELLS, rule 6: {c} of {n} pass the ticks"); sys.exit()

LASTS = {"1st": "own_print", "2nd": "second"}; GOT, HOW, moved, lost, names = {}, {}, [], [], {r["sheet"]: r["name"] for r in record.records(RP.RUN.name)}
store.ROOT, store.UNDER = NEW, OLD
for ed, ids in IDS.items():
    for i in ids:
        a, b = old(ed, WAS[ed], i), new(ed, LASTS[ed], i)
        if placed(a):
            if not placed(b): lost.append((i[:8], names[i], b["declined"]))
            elif gap(a["answer"]["gcps"], b["answer"]["gcps"]) > 0.5: moved.append((i[:8], names[i], round(gap(a["answer"]["gcps"], b["answer"]["gcps"]))))
        elif placed(b): GOT[i] = b; HOW[i] = b["answer"].get("by") or ("outer line" if any(v["why"].startswith("outer") for v in new(ed, "corners", i)["answer"].values()) else "skew" if "S10" in (a["declined"] or "") else "numbers" if "S23" in (a["declined"] or "") else "other")
total = sum(placed(new(ed, LASTS[ed], i)) for ed in IDS for i in IDS[ed]); D = reference()
print(f"NO HARM {'met' if not lost and not moved else 'MISSED'}: stopped now {lost}, moved {moved}"); print(f"placed {total} of 566; new {len(GOT)}:", dict(Counter(HOW.values())))
for i in sorted(GOT, key=lambda i: (HOW[i], names[i] or "")): print(f"  {i[:8]}  {(names[i] or '')[:22]:24}{HOW[i]:28}{'no reference' if i not in D else f'{D[i]:.0f} m'}")
over = [names[i] for i, v in D.items() if v > 100]; print(f"RIGHT: {len(D) - len(over)} of {len(D)} within 100 m; over: {over}")
from vma_place import own_print as O, open_side          # planted cells, rules 4 and 7
n = bad = 0; own = Counter()
for ed, ids in IDS.items():
    E = modules.edition(ed)["modules"]
    for i in ids:
        if old(ed, "type", i)["answer"]["type"] != "double" or not placed(new(ed, "own_print", i)): continue
        g = {**E["all"]["own_print"], **E["edition"]["own_print"]}; O.CELLS.clear(); O.CELLS.update(CELL[ed] if (CELL := globals().setdefault("CELL", {})).get(ed) else CELL.setdefault(ed, rd(Path(O.resolve(g["cells"])))["cells"])); cell = O.CELLS.get(i)
        if not cell: continue
        q = {c: v["px"] for c, v in new(ed, "corners", i)["answer"].items()}; _, _, l, r, *_ = sides(q); true = new(ed, "own_print", i)["answer"]["frame"]["frame_km"]; own[ed] += 1
        numbers = [(b["corner"], b["level"], b["km"]) for b in new(ed, "box_numbers", i)["answer"] if b["km"] is not None]; arg = (g["shape"] * (O.H / O.W) / O.height_over_width(q), (l + r) / 2 / g["px_per_km"]); boxes = 2 if len(old(ed, "type", i)["answer"]["open"]) == 1 else 4
        for dx in (-37.5, 0, 37.5):
            for dy in (-50, 0, 50):
                if not (dx or dy): continue
                a = (*arg, [cell[0] + dx, cell[1] + dx, cell[2] + dy, cell[3] + dy], boxes); f, how = O.settle(numbers, *a); n += 1
                if f and max(abs(x - y) for x, y in zip(f["frame_km"], true)) > 1: bad += 1; print("   wrong cell taken:", names[i], i[:8], dx, dy, f["frame_km"], "true", true)
print(f"PLANTED CELLS, rules 4 and 7: {bad} of {n} taken, on {dict(own)} sheets")
n = a = b = 0          # planted corners, rule 3
for ed, ids in IDS.items():
    for i in ids:
        if not placed(new(ed, LASTS[ed], i)): continue
        q = {c: v["px"] for c, v in new(ed, "corners", i)["answer"].items()}
        for c in q:
            for sx in (-42.4, 42.4):
                for sy in (-42.4, 42.4): w = {**q, c: [q[c][0] + sx, q[c][1] + sy]}; n += 1; a += uneven(w, .0045, .0045); b += uneven(w, .0045, .01)
print(f"PLANTED CORNERS, rule 3: of {n} moved by 60 px the old limits catch {a}, the new {b}")
