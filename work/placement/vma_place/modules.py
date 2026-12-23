"""Run one module on the sheets that need it. A sheet whose result is done is skipped, so a run can be stopped and
resumed.

    vma-place run corners [--type double] [--edition 2nd] [--sheets 20 | id,id] [--jobs 2]
    vma-place run cut --download 500                the only way anything is fetched: at most 500 requests
    vma-place status [--edition 2nd]
    vma-place sheets [ID] [--run NAME]              state of every sheet, and what it needs from a person
    vma-place routing OUT.json [--edition 2nd]     every decision in one file, in the form of the old runner

A module is a Python module with two functions:
    setup(settings)  once per process. Files read here count as inputs of every sheet.
    one(sheet)       -> (answer, declined). `sheet` is a store.Sheet. `declined` is None, or the reason in words.
                        Must not keep data from one sheet to the next: the next sheet's record would miss that
                        file."""

from __future__ import annotations
import argparse, importlib, json, os, subprocess, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple
from . import store
from .paths import PYTHON, resolve


class Module(NamedTuple):
    code: str  # Python module
    env: str = "default"  # environment in paths.PYTHON
    whole: bool = False  # one result for the whole edition (its sheet is called "series")
    first: tuple = ()  # quick modules that `run` brings up to date before this one


# in the order they run
MODULES = {
    "cut": Module("vma_place.cut"),
    "type": Module("vma_place.sheet_type", first=("cut",)),  # single, double or odd: settings follow it
    "net_corners": Module(
        "vma_place.net_corners", "train", first=("type",)
    ),  # the network finder; off unless a type asks for it
    "corners": Module("vma_place.corners", first=("net_corners",)),
    "strips": Module("vma_place.strips", first=("corners",)),  # cut, round 2
    "ticks": Module(
        "vma_place.ticks", "train", first=("corners",)
    ),  # read: five small readers, each in the environment it needs
    "grades": Module("vma_place.grades", "train", first=("strips",)),
    "strip_text": Module("vma_place.strip_text", "vlm", first=("strips",)),
    "margin": Module("vma_place.margin", "vlm", first=("cut",)),
    "diagram": Module("vma_place.diagram", "vlm", first=("margin",)),
    "scale": Module("vma_place.scale", whole=True),
    "place": Module(
        "vma_place.place", first=("scale", "corner_km")
    ),  # check: put the sheet on the ground, then test it
    "tick_labels": Module("vma_place.tick_labels", "vlm", first=("place",)),
    "check": Module("vma_place.check", first=("place", "tick_labels")),
    "neighbours": Module("vma_place.neighbours", whole=True, first=("check",)),
    "corner_km": Module(
        "vma_place.corner_km", "vlm", first=("corners",)
    ),  # read, double sheets: the km printed at the corners
    "km_box": Module(
        "vma_place.km_box", "vlm", first=("type",)
    ),  # check, double sheets: the corner from the km box alone
    "box_numbers": Module(
        "vma_place.box_numbers", "vlm", first=("corners",)
    ),  # read, double sheets: both km numbers at each corner
    "own_print": Module(
        "vma_place.own_print", first=("box_numbers",)
    ),  # check, double sheets: the frame from the print, the catalogue as a claim
    "decide": Module("vma_place.decide", first=("neighbours", "km_box")),
    # decide: one rule for both lists (docs/research/general-structure.md).
    # The rules before it, no longer part of a run: own_print, decide, joins, second.
    "judge": Module("vma_place.judge", "train", first=("neighbours", "km_box", "box_numbers")),
    "edges": Module("vma_place.edges", whole=True, first=("judge",)),
    "verdict": Module("vma_place.judge", "train", first=("edges",)),
    "joins": Module(
        "vma_place.joins", whole=True, first=("decide",)
    ),  # check: does the map go on into the next sheet?
    "second": Module(
        "vma_place.second", "train", first=("joins", "own_print")
    ),  # what the print settles where `decide` stops
}
EDITIONS = Path(__file__).resolve().parent / "profiles"


def edition(name: str) -> dict:
    """{sheets, modules}: the edition's sheet list, and the settings of every module (all, by type, by edition:
    store.settings_of)."""
    e, t = (
        json.loads((EDITIONS / f"{name}.json").read_text()),
        json.loads(Path(os.environ.get("VMA_TYPES") or EDITIONS / "types.json").read_text()),
    )  # a trial brings its own settings, and its own VMA_RESULTS
    for m in [x for s in t["types"].values() for x in s]:
        if m in ("cut", "type"):
            raise SystemExit(f"types.json: {m} runs before the type is known")
    return {"sheets": e["sheets"], "modules": {"all": t["all"], "types": t["types"], "edition": e["modules"]}}


WAITED = 3  # exit code: nothing failed, but a sheet still waits for something


def worst(codes) -> int:
    """One exit code for several commands. A killed program has a negative code: it must not hide behind a 0."""
    codes = list(codes)
    return 1 if any(c not in (0, WAITED) for c in codes) else max(codes, default=0)


def names() -> list[str]:
    return sorted(f.stem for f in EDITIONS.glob("*.json") if f.stem not in ("types", "series"))


def sheets(ed: dict, want: str | None) -> list[str]:
    """All sheets, the first N, or those whose id starts with one of the given strings."""
    ids = sorted(r["sheet"] for r in json.loads(Path(resolve(ed["sheets"])).read_text())["rows"])
    if not want:
        return ids
    if want.isdigit() and len(want) < 4:
        return ids[: int(want)]
    out = [i for w in want.split(",") for i in ids if i.startswith(w.strip())]
    if not out:
        raise SystemExit(f"no sheet starts with {want}")
    return out


_W: dict = {}  # this process's module, reads log and shared inputs


def _open(module: str, target: str, settings: dict, ids: list[str]):
    """Set the module up in this process, once. Runner files loaded before it are not part of its code."""
    log = store.Reads()
    before = store.local_code()
    log.start()
    m = importlib.import_module(target)
    m.setup({**settings["all"].get(module, {}), **settings["edition"].get(module, {})})
    _W.update(m=m, log=log, before=before, shared=log.stop(), module=module, settings=settings, ids=ids)


def _one(ed: str, sid: str) -> tuple[str, str, str]:
    try:
        s = store.Sheet(ed, sid, _W["module"], _W["settings"], _W["ids"])
    except store.Waiting as e:
        return sid, "waiting", str(e)
    t = time.time()
    _W["log"].start()
    try:
        answer, declined = _W["m"].one(s)
    except store.Waiting as e:
        return sid, "waiting", str(e)
    except Exception as e:
        return sid, "error", f"{type(e).__name__}: {e}"
    finally:
        _W["log"].on = False
    try:
        reads = _W["log"].stop()
    except RuntimeError as e:
        return sid, "error", str(e)
    store.save(
        s,
        answer,
        declined,
        sorted({*_W["shared"], *reads}),
        (store.local_code() | _W["log"].code) - _W["before"],
        time.time() - t,
    )
    return sid, "declined" if declined else "answered", declined or ""


def type_of(ed: str, sid: str, settings: dict) -> str:
    return (
        store.load(ed, "type", sid)["answer"]["type"]
        if store.state(ed, "type", sid, settings)[0] == "done"
        else "not known"
    )


def run(module: str, ed: str, want: str | None, jobs: int, kind: str | None = None) -> int:
    E = edition(ed)
    settings = E["modules"]
    target = MODULES[module].code
    every = sheets(E, None)
    ids = ["series"] if MODULES[module].whole else sheets(E, want)
    if kind and not MODULES[module].whole:
        ids = [i for i in ids if type_of(ed, i, settings) == kind]
    todo = [i for i in ids if store.state(ed, module, i, settings)[0] != "done"]
    print(
        f"{module}, {ed} edition: {len(ids)} sheets, {len(ids) - len(todo)} done already, {len(todo)} to run",
        flush=True,
    )
    if not todo:
        return 0
    n, t, tiles = Counter(), time.time(), 0

    def note(r):
        nonlocal tiles
        sid, what, why = r
        n[what] += 1
        if what == "waiting" and " tiles not saved" in why:
            tiles += int(why.split()[0])
        if what == "error" or what == "waiting" and n[what] <= 5:
            print(f"  {sid[:8]} {what}: {why}", flush=True)
        if sum(n.values()) % 25 == 0:
            print(f"  {sum(n.values())} of {len(todo)}, {time.time() - t:.0f} s", flush=True)

    if jobs > 1:
        with ProcessPoolExecutor(jobs, initializer=_open, initargs=(module, target, settings, every)) as pool:
            for r in pool.map(_one, [ed] * len(todo), todo):
                note(r)
    else:
        _open(module, target, settings, every)
        for i in todo:
            note(_one(ed, i))
    print(", ".join(f"{v} {k}" for k, v in n.items()) + f" in {time.time() - t:.0f} s")
    if tiles:
        print(f"  {tiles} tiles to download: --download {tiles} (sheets that need nothing new are done)")
    return 1 if n["error"] else WAITED if n["waiting"] else 0


def status(ed: str) -> int:
    E = edition(ed)
    ids = sheets(E, None)
    print(f"{ed} edition, {len(ids)} sheets\n{'module':10}{'done':>6}{'declined':>10}{'stale':>7}{'missing':>9}")
    for m in MODULES:
        if m not in E["modules"]["edition"]:
            continue
        own = ["series"] if MODULES[m].whole else ids
        st = {i: store.state(ed, m, i, E["modules"]) for i in own}
        c = Counter(s for s, _ in st.values())
        no = sum(bool(store.load(ed, m, i)["declined"]) for i in own if st[i][0] == "done")
        print(f"{m:10}{c['done']:>6}{no:>10}{c['stale']:>7}{c['missing']:>9}")
        for why, k in Counter(w for s, w in st.values() if s == "stale").most_common(3):
            print(f"    stale, {k} sheets: {why}")
    if "type" in E["modules"]["edition"]:
        kinds = {i: type_of(ed, i, E["modules"]) for i in ids}
        by = Counter(kinds.values())
        print("by type: " + ", ".join(f"{by[k]} {k}" for k in (*E["modules"]["types"], "not known") if by[k]))
        for m, word in (("corners", "stopped at a corner"), ("verdict", "to a person")):
            if m not in E["modules"]["edition"]:
                continue
            r = {i: store.load(ed, m, i) for i in ids if store.state(ed, m, i, E["modules"])[0] == "done"}
            no = Counter(kinds[i] for i, x in r.items() if x["declined"])
            all_ = Counter(kinds[i] for i in r)
            print(f"    {word}: " + ", ".join(f"{no[k]} of {all_[k]} {k}" for k in E["modules"]["types"]))
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="vma-place")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("module", choices=MODULES)
    r.add_argument("--sheets")
    r.add_argument("--jobs", type=int, default=1)
    r.add_argument("--type", choices=("single", "double", "odd"))
    r.add_argument(
        "--download", type=int, default=0, help="allow this many requests to the tile host (default: none)"
    )
    s = sub.add_parser("status")
    w = sub.add_parser("sheets", help="one record for each sheet, and what a person has to do: record.py")
    w.add_argument("sheet", nargs="?")
    w.add_argument("--run")
    w.add_argument("--out")
    h = sub.add_parser("help", help="put a person's answers on a finished run: help.py")
    h.add_argument("run")
    h.add_argument("answers", nargs="?")
    h.add_argument("--folder", default="helped")
    o = sub.add_parser("routing")
    o.add_argument("out")
    for p in (r, s):
        p.add_argument("--edition", choices=names(), help="default: every edition that has the module")
    o.add_argument("--edition", default="2nd", choices=names())
    a = ap.parse_args(argv)
    if a.cmd == "help":
        from . import help

        return help.command(a.run, a.answers, a.folder)
    if a.cmd == "sheets":
        from . import record

        return record.command(a.sheet, a.run, a.out)
    if a.cmd == "status":
        return max(status(e) for e in ([a.edition] if a.edition else names()))
    if a.cmd == "routing":
        from . import decide

        E = edition(a.edition)
        ids = sheets(E, None)
        bad = [i for i in ids if store.state(a.edition, "decide", i, E["modules"])[0] != "done"]
        if bad:
            raise SystemExit(f"{len(bad)} sheets have no up-to-date decision: run decide first")
        R = decide.routing([store.load(a.edition, "decide", i) for i in ids])
        Path(a.out).write_text(json.dumps(R, indent=1, ensure_ascii=False))
        print(len(R["placed"]), "placed,", len(R["to_person"]), "to a person ->", a.out)
        return 0
    if not a.edition:
        eds = [e for e in names() if a.module in edition(e)["modules"]["edition"]]
        return worst([subprocess.call([sys.executable, "-m", "vma_place.cli", *argv, "--edition", e]) for e in eds])
    if a.module not in edition(a.edition)["modules"]["edition"]:
        raise SystemExit(f"{a.module} is not set up for the {a.edition} edition yet")
    os.environ["VMA_DOWNLOAD"] = str(a.download)
    if a.download:
        a.jobs = 1  # the limit counts in one process
    only = (
        ["--sheets", a.sheets] if a.sheets and a.module != "decide" else []
    )  # decide needs the scale of the whole edition
    for m in (
        m
        for m in (() if os.environ.get("VMA_IN_ENV") else MODULES[a.module].first)
        if m in edition(a.edition)["modules"]["edition"]
    ):  # each in its own process, so each records only its own code
        rc = subprocess.call([sys.executable, "-m", "vma_place.cli", "run", m, "--edition", a.edition, *only])
        if worst([rc]) == 1:  # a sheet that waits does not hold up the others
            return 1
    exe = PYTHON[MODULES[a.module].env]
    if exe != sys.executable and not os.environ.get(
        "VMA_IN_ENV"
    ):  # this module needs another environment: start again there, once
        env = {
            **os.environ,
            "VMA_IN_ENV": "1",
            "PYTHONPATH": os.pathsep.join(
                [str(Path(__file__).resolve().parents[1]), os.environ.get("PYTHONPATH", "")]
            ),
        }
        return subprocess.call(
            [exe, "-m", "vma_place.cli", *argv] + ([] if "--edition" in argv else ["--edition", a.edition]), env=env
        )
    return run(a.module, a.edition, a.sheets, a.jobs, a.type)
