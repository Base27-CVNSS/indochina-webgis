"""Does the code still say what a finished run said? One module at a time, each sheet with the inputs it had in that run, so a change is
tested alone and in seconds. Writes nothing.

    VMA_MAIN=... python3 work/placement/score/replay.py [module,module | all] [sheets per module, or all, or id,id]
Reference: work/placement/runs/modules-2026-12-20-a (VMA_REPLAY_RUN for another).
VMA_REPLAY_OUT=FOLDER: what differs is saved there, and the modules after it use it: what would a change do to the whole run?"""

import importlib, json, os, random, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
RUN = Path(os.environ.get("VMA_REPLAY_RUN") or REPO / "work/placement/runs/modules-2026-12-20-a")
OUT = os.environ.get("VMA_REPLAY_OUT")
if OUT:  # the settings may have changed with the code: this repository's own, with the run's rough corners
    Path(OUT).mkdir(parents=True, exist_ok=True)
    t = json.loads((REPO / "work/placement/vma_place/profiles/types.json").read_text())
    was = json.loads((RUN / "types.json").read_text())["all"]
    t["all"]["cut"]["rough"], t["all"]["net_corners"]["folds"] = was["cut"]["rough"], was["net_corners"]["folds"]
    (Path(OUT) / "types.json").write_text(json.dumps(t, indent=1))
    os.environ.update(VMA_RESULTS=OUT, VMA_RESULTS_UNDER=str(RUN / "results"), VMA_TYPES=str(Path(OUT) / "types.json"))
else:
    os.environ.update(VMA_RESULTS=str(RUN / "results"), VMA_TYPES=str(RUN / "types.json"))
sys.path.insert(0, str(REPO / "work/placement"))
from vma_place import modules, store
from vma_place.paths import PYTHON

store.state = lambda *a: ("done", "")  # the saved answers are the reference, whatever code wrote them


class Sheet:
    """What a module sees of a sheet, answered from the run."""

    def __init__(self, ed, sid, module, settings, ids):
        self.all = settings
        self.edition, self.id, self.ids, self.settings = ed, sid, ids, store.settings_of(settings, ed, module, sid)

    def get(self, module, sheet=None):
        r = store.load(self.edition, module, sheet or self.id)
        if OUT and r:  # a saved answer carries the settings of its run; a change is tried with today's
            r["settings"] = store.settings_of(self.all, self.edition, module, sheet or self.id)
        return r


def plain(x):
    return json.loads(json.dumps(x))


def one(ed: str, name: str, n: str) -> int:
    E = modules.edition(ed)
    S = E["modules"]
    ids = modules.sheets(E, None)
    M = modules.MODULES[name]
    own = ["series"] if M.whole else ids
    if "," in n:  # these sheets only
        own = [i for i in own if M.whole or i[:8] in n.split(",")]
    elif n != "all" and not M.whole and int(n) < len(own):
        own = sorted(random.Random(20261221).sample(own, int(n)))
    m = importlib.import_module(M.code)
    m.setup({**S["all"].get(name, {}), **S["edition"].get(name, {})})
    t, bad = time.time(), []
    for i in own:
        f = RUN / "results" / ed / name / f"{i}.json"
        was = json.loads(f.read_text()) if f.exists() else None
        answer, declined = m.one(Sheet(ed, i, name, S, ids))
        if was is None or (plain(answer), declined) != (was["answer"], was["declined"]):
            bad.append(i[:8])
            if OUT:
                p = store.path(ed, name, i)
                p.parent.mkdir(parents=True, exist_ok=True)
                said = {"answer": plain(answer), "declined": declined, "settings": store.settings_of(S, ed, name, i)}
                p.write_text(json.dumps(said, ensure_ascii=False))
    print(
        f"{name:12}{ed}  {len(own) - len(bad)} of {len(own)} the same, {time.time() - t:.0f} s"
        + (f"  DIFFERENT {bad[:8]}" if bad else ""),
        flush=True,
    )
    return len(bad)


if __name__ == "__main__":
    want, n = (sys.argv[1:] + ["all", "8"][len(sys.argv) - 1 :])[:2]
    if len(sys.argv) > 3:
        sys.exit(min(one(sys.argv[3], want, n), 1))
    bad = 0
    for ed in modules.names():
        for m in modules.MODULES:
            if m in modules.edition(ed)["modules"]["edition"] and (want == "all" or m in want.split(",")):
                bad += subprocess.call(
                    [PYTHON[modules.MODULES[m].env], __file__, m, n, ed],
                    env={
                        **os.environ,
                        "PYTHONPATH": os.pathsep.join(
                            [str(REPO / "work/placement"), os.environ.get("PYTHONPATH", "")]
                        ),
                    },
                )
    print("ALL THE SAME" if not bad else f"{bad} module runs differ or failed")
    sys.exit(bool(bad))
