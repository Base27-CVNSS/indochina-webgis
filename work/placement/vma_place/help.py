"""A person's answers on a finished run. The run is not touched: an answer, and every step that follows from it, goes into
RUN/helped/. A clicked corner takes the place of the program's; the same steps and the same checks then run again for that
sheet alone. The two numbers that come from all sheets (scale) and the look across neighbours stay as the run had them.

    vma-place help RUN [ANSWERS]      ANSWERS: work/placement/answers/RUN, one SHEET/corner.json for each sheet

Contract: work/placement/CONTRACT.md. Only corners can be answered so far."""

from __future__ import annotations
import json, os, subprocess, sys
from pathlib import Path
from . import modules, record, store
from .paths import REPO, rel
from .shape import CORNERS

FOLDER = "helped"


def put(ed: str, sheet: str, answer: dict, file: Path, settings: dict) -> bool:
    """The sheet's corners with the clicked ones in place. False: nothing was clicked."""
    clicked = {c: p for c, p in answer["answer"].items() if p != "cannot tell"}
    if not clicked:
        return False
    assert set(clicked) <= set(CORNERS) and answer["sheet"] == sheet, file
    own = json.loads((store.UNDER / ed / "corners" / f"{sheet}.json").read_text())["answer"]
    q = {
        c: {"px": [float(v) for v in clicked[c]], "why": "clicked by a person"} if c in clicked else own[c]
        for c in own
    }
    no = [f"{c} {v['why']}" for c, v in q.items() if v["why"].startswith("none")]
    store.save(store.Sheet(ed, sheet, "corners", settings), q, "; ".join(no) or None, [str(file)], set(), 0)
    return True


def command(run: str, answers: str | None = None, folder: str = FOLDER) -> int:
    base = REPO / "work/placement/runs" / run
    root, under = base / folder, base / "results"
    given = Path(answers) if answers else REPO / "work/placement/answers" / run
    os.environ.update(VMA_RESULTS=str(root), VMA_RESULTS_UNDER=str(under), VMA_TYPES=str(under.parent / "types.json"))
    store.ROOT, store.UNDER = root, under
    for ed, steps in record.STEPS.items():
        E = modules.edition(ed)
        known = set(modules.sheets(E, None))
        files = {f.parent.name: f.resolve() for f in sorted(given.glob("*/corner.json")) if f.parent.name in known}
        ids = [i for i, f in files.items() if put(ed, i, json.loads(f.read_text()), f, E["modules"])]
        if not ids:
            continue
        for m in steps[steps.index("corners") + 1 :]:
            if modules.MODULES[m].whole:
                continue
            call = [sys.executable, "-m", "vma_place.cli", "run", m, "--edition", ed, "--sheets", ",".join(ids)]
            if rc := subprocess.call(call):
                return rc
    print(f"results: {rel(root)}")
    return 0
