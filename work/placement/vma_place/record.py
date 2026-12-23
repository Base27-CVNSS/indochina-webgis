"""One record for each sheet: what it is, what the catalogue claims, what was found, its state, why, and what it needs next.
Built from the steps' saved results each time it is asked for, never saved as a source and never edited. Contract: work/placement/CONTRACT.md.

    vma-place sheets                        counts, and the work list: every sheet that needs a person
    vma-place sheets 7d1e69                 the whole record of one sheet
    vma-place sheets --run NAME             the same for a finished run in work/placement/runs, as it was saved
    vma-place sheets --out FILE.json        every record"""

from __future__ import annotations
import json, os
from collections import Counter
from pathlib import Path
from . import modules, store
from .paths import REPO, resolve
from .shape import CORNERS, ORIGIN

INPUTS = "REPO/work/placement/inputs/"
ROUTE = {"1st": "print first", "2nd": "catalogue first"}
STATES = ("not finished", "placed", "placed with help", "needs a person")
TASKS = {  # in the order a person should do them: what comes after may be settled by what comes before
    "edge": "look: is the frame cut off by the edge of the scan?",
    "corner": "click the corner",
    "corners": "click all four corners",
    "ticks": "mark two ticks on each axis and type their grades",
    "km": "type the km numbers at the corners",
    "number": "type the sheet number printed in the margin",
    "look": "look at the sheet: the answers given do not settle it",
}


# the steps a sheet needs, in order, on its route (scripts/placement/clean_run.sh)
STEPS = {
    "1st": "cut type net_corners corners box_numbers verdict".split(),
    "2nd": "cut type net_corners corners strips ticks grades strip_text margin diagram corner_km km_box box_numbers "
    "scale place tick_labels check neighbours judge edges verdict".split(),
}
LAST = {ed: steps[-1] for ed, steps in STEPS.items()}  # the step that decides
BEFORE = {"1st": ("own_print",), "2nd": ("second", "decide")}  # and in runs older than 21 Dec 2026
TASK_OF = {  # what the decision says (judge.py) -> what a person can do about it
    "whole_scan objects": "edge",
    "shape objects": "corners",
    "open_side objects": "corners",
    "km_box objects": "corners",
    "ruler objects": "corners",
    "scale objects": "corners",
    "cell_lines objects": "km",
    "nothing for the frame": "corners",
    "the margin objects": "km",
    "the diagram objects": "number",
    "nothing says where it lies": "km",
}


def last_of(ed: str, sid: str) -> tuple[str, dict | None]:
    """(the step that decided, its result)"""
    for m in (LAST[ed], *BEFORE[ed]):
        if r := store.load(ed, m, sid):
            return m, r
    return LAST[ed], None


def needs(signals: list[str], corners: dict) -> list[dict]:
    """[{task, at}] for a person, first things first. at: the corners in doubt."""
    doubt = {c for c, v in corners.items() if v["why"].startswith("none")}
    out: dict = {}
    for s in signals:
        if s in TASK_OF or s.startswith("only ") or s == "two claims pass":
            t = TASK_OF.get(s, "look")
            out[t] = list(CORNERS) if t == "corners" else []
            continue
        if s.startswith("corner not found"):
            continue  # in doubt already
        code, _, text = s.partition(" ")
        if code in ("S21", "S22"):
            doubt |= set(text.rpartition(":")[2].split())
        task = {"S8": "edge", "S12": "ticks", "S18": "ticks", "S20": "ticks", "S23": "km"}.get(code)
        task = task or {"S7": "number", "S9": "number", "S19": "number"}.get(code)
        if task:
            out[task] = []
        elif code not in ("S3", "S21", "S22"):  # S6, S10, S11b: the frame's shape is wrong; no method: no frame
            out["corners"] = list(CORNERS)
            if not code.startswith("S"):
                out["km"] = []
    if doubt:  # these corners first; the shape is judged again after them
        out.pop("corners", None)
        out["corner"] = [c for c in CORNERS if c in doubt]
    for t in ("corner", "corners"):  # a person is not asked for the same corner twice
        if t in out:
            out[t] = [c for c in out[t] if not corners.get(c, {}).get("why", "").startswith("clicked")]
            if not out[t]:
                del out[t]
    return [{"task": t, "at": out[t]} for t in TASKS if t in out] or [{"task": "look", "at": []}]


def stopped(last: dict) -> list[str]:
    """Why the deciding step did not place a sheet. Empty only if it gave an answer: no answer is never a placement."""
    why = [w for w in (last["declined"] or "").split("; ") if w]
    return why or ([] if last["answer"] else ["no method for this edge"])


def record(ed: str, sid: str, catalogue: dict, names: dict, seen: dict, E: dict | None) -> dict:
    """E: the edition's settings, to ask whether results are up to date; None for a finished run."""
    get = lambda m, s=sid: (store.load(ed, m, s) or {}).get("answer")
    step, last = last_of(ed, sid)
    helped = bool(store.UNDER) and store.path(ed, "corners", sid).exists()
    late = None
    if E and (helped or not store.UNDER):
        steps = (
            (m, store.state(ed, m, "series" if modules.MODULES[m].whole else sid, E["modules"])) for m in E["steps"]
        )
        late = next((f"{m}: {st}" + (f", {why}" if why else "") for m, (st, why) in steps if st != "done"), None)
    elif last is None:
        late = f"{LAST[ed]}: missing"
    cut, kind, corners, a = (
        get("cut") or {},
        get("type") or {},
        get("corners") or {},
        (last or {}).get("answer") or {},
    )
    out = {
        "sheet": sid,
        "name": a.get("name") or names.get(sid),
        "route": ROUTE[ed],
        "scan_px": cut.get("scan"),
        "edge": seen.get(sid, {}).get("edge") or kind.get("type"),  # a person's look wins
        "edge_by_program": kind.get("type"),
        "open": kind.get("open"),
        "broken": kind.get("broken"),
        "size": (kind.get("size") or {}).get("group"),
        "claim": {"catalogue_km": catalogue.get(sid)},
        "corners": corners or None,
    }
    if late:
        return {**out, "state": "not finished", "why": [late], "needs": []}
    why = stopped(last)
    if step == "verdict":
        a = a if a["frame"] else a["nearest"] and {**a["nearest"], "claims": a["claims"]} or {"claims": []}
        frame = a.get("frame")
        out["checks"] = next((x["said"] for x in a["claims"] if x["frame"] == frame), None)
    elif ed == "2nd":
        said, p = get("check")["printed_cell"], a["frame_km"]
        c = catalogue.get(sid)
        same = said and c and abs(said[0] - ORIGIN[0] - c[0]) < 1 and abs(said[1] - ORIGIN[1] - c[2]) < 1
        other = (get("neighbours", "series") or {}).get(sid)
        out["checks"] = {
            "printed cell": "none named" if not said else "agrees" if same else "differs",
            "ticks": get("check")["tick_frame"],
            "neighbour diagram": {None: "no answer", False: "agrees", True: "differs"}[other],
            "overruled": a.get("overruled", []),
        }
        frame = [
            round(p[0] - ORIGIN[0], 2),
            round(p[1] - ORIGIN[0], 2),
            round(p[2] - ORIGIN[1], 2),
            round(p[3] - ORIGIN[1], 2),
        ]
    else:
        out["checks"] = {"printed km": a.get("how")}
        frame = (a.get("frame") or {}).get("frame_km")
    placement = {"frame_km": frame, "gcps": a.get("gcps")} if frame else None
    if why:
        return {
            **out,
            "state": "needs a person",
            "why": why,
            "needs": needs(why, corners),
            "placement_if_right": placement,
        }
    return {
        **out,
        "state": "placed with help" if helped else "placed",
        "why": [],
        "needs": [],
        "placement": placement,
    }


def records(run: str | None = None, want: str | None = None) -> list[dict]:
    if run:
        base = REPO / "work/placement/runs" / run
        store.ROOT = base / "results"
        if not store.ROOT.is_dir():
            raise SystemExit(f"no saved results in {store.ROOT}")
        os.environ["VMA_TYPES"] = str(base / "types.json")
        if (base / "helped").is_dir():  # a person's answers, and what followed from them (help.py)
            store.ROOT, store.UNDER = base / "helped", base / "results"
    read = lambda f: json.loads(Path(resolve(INPUTS + f)).read_text())
    names, out = read("sheet-names.json")["names"], []
    seen = read("edge-checked.json")["sheets"]
    for ed in LAST:
        E, cells = modules.edition(ed), read(f"catalogue-cells-{ed}.json")["cells"]
        for sid in modules.sheets(E, None):
            if not want or sid.startswith(want):
                out.append(
                    record(ed, sid, cells, names, seen, {**E, "steps": STEPS[ed]} if store.UNDER or not run else None)
                )
    return out


def ask(need: dict) -> str:
    return TASKS[need["task"]] + (" " + ", ".join(need["at"]) if need["task"] == "corner" else "")


def command(want: str | None, run: str | None, out: str | None) -> int:
    R = records(run, want)
    if not R:
        raise SystemExit(f"no sheet starts with {want}")
    if out:
        Path(out).write_text(json.dumps(R, indent=1, ensure_ascii=False))
        print(f"{len(R)} records -> {out}")
        return 0
    if want:
        print(json.dumps(R[0] if len(R) == 1 else R, indent=1, ensure_ascii=False))
        return 0
    edges = [e for e in ("single", "double", "odd", None) if any(r["edge"] == e for r in R)]
    line = lambda word, rows: print(
        f"{word:52}" + "".join(f"{sum(r['edge'] == e for r in rows):>8}" for e in edges) + f"{len(rows):>8}"
    )
    print(f"{'':52}" + "".join(f"{e or 'unknown':>8}" for e in edges) + f"{'all':>8}")
    for s in STATES:
        line(s, [r for r in R if r["state"] == s])
    person = [r for r in R if r["state"] == "needs a person"]
    if person:
        print("\nneeds next")
    for t, words in TASKS.items():
        if rows := [r for r in person if r["needs"][0]["task"] == t]:
            line("  " + words, rows)
    if person:
        print("\nsheet     edge    needs, in this order")
    for r in sorted(
        person, key=lambda r: (list(TASKS).index(r["needs"][0]["task"]), r["edge"] or "", r["name"] or "")
    ):
        then = "; then maybe " + ", ".join(n["task"] for n in r["needs"][1:]) if r["needs"][1:] else ""
        print(f"{r['sheet'][:8]}  {r['edge']:8}{(r['name'] or '')[:24]:26}{ask(r['needs'][0])}{then}")
    late = Counter(r["why"][0] for r in R if r["state"] == "not finished")
    for why, n in late.most_common(5):
        print(f"not finished, {n} sheets: {why}")
    return 0
