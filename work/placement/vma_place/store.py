"""One small result file per sheet, per module: results/<edition>/<module>/<sheet>.json.

A result holds the answer, or why the module declined, and everything the answer was made from: the settings, the
sha256 of every
file read, of every code file loaded, and of every other result used. It is "done" while all of those are unchanged,
else "stale".
Modules see each other only through `Sheet.get`, so a module that reruns and gives the same answer makes nothing
after it stale.

Not seen: a change of Python packages (versions are recorded, not compared), and a file that was looked for and not
found."""

from __future__ import annotations
import hashlib, json, os, sys
from pathlib import Path
from .paths import REPO, rel, resolve
from .files import machine_file, outside, sha256

ROOT = Path(os.environ.get("VMA_RESULTS") or REPO / "work/placement/results")
# A finished run underneath: read where ROOT has nothing, never written. Its results stand as they are, but for a sheet
# that has another answer in ROOT: there, what was made from the old answer is stale (help.py).
UNDER = Path(os.environ["VMA_RESULTS_UNDER"]) if os.environ.get("VMA_RESULTS_UNDER") else None
# VMA_UNDER_CHECKED=1 (stale_run.sh): a result underneath is checked like one of ROOT's, against today's code, settings and inputs.
CHECKED = os.environ.get("VMA_UNDER_CHECKED") == "1"


class Waiting(Exception):
    """A result this sheet needs is missing or stale."""


def path(edition: str, module: str, sheet: str) -> Path:
    return ROOT / edition / module / f"{sheet}.json"


def load(edition: str, module: str, sheet: str) -> dict | None:
    p = path(edition, module, sheet)
    if UNDER and not p.exists():
        p = UNDER / edition / module / p.name
    return json.loads(p.read_text()) if p.exists() else None


def said(r: dict) -> str:
    """Hash of what a result says, whatever it was made from."""
    return hashlib.sha256(json.dumps([r["answer"], r["declined"]], sort_keys=True).encode()).hexdigest()


def settings_of(settings: dict, edition: str, module: str, sheet: str) -> dict:
    """What holds for this sheet: every sheet's values, then its type's, then its edition's. The type is asked for
    only when some type
    has a value for this module, so a module that needs none does not wait for it."""
    own = {k: t.get(module) for k, t in settings["types"].items()}
    mine = {}
    if any(own.values()) and sheet != "series":
        st, why = state(edition, "type", sheet, settings)
        if st != "done":
            raise Waiting(f"type is {st} for {sheet[:8]}")
        mine = own[load(edition, "type", sheet)["answer"]["type"]] or {}
    return {**settings["all"].get(module, {}), **mine, **settings["edition"].get(module, {})}


_STATE: dict = {}  # asked once per command: 348 decisions may all lean on one result, and that one on 348 others


def state(edition: str, module: str, sheet: str, settings: dict) -> tuple[str, str]:
    """('done' | 'stale' | 'missing', reason). `settings`: modules.edition."""
    k = (edition, module, sheet)
    if k not in _STATE:
        _STATE[k] = _state(edition, module, sheet, settings)
    return _STATE[k]


def _state(edition: str, module: str, sheet: str, settings: dict) -> tuple[str, str]:
    r = load(edition, module, sheet)
    if r is None:
        return "missing", ""
    if UNDER and not CHECKED and not path(edition, module, sheet).exists():
        if (
            sheet == "series"
        ):  # what comes from all sheets stays the program's own: one person's click does not move it
            return "done", ""
        return _needs(r, edition, settings)
    try:
        own = settings_of(settings, edition, module, sheet)
    except Waiting as e:
        return "stale", str(e)
    if r["settings"] != own:
        return "stale", "settings changed"
    for kind in ("code", "reads"):
        for p, h in r[kind].items():
            f = Path(resolve(p))
            if not f.exists():
                return "stale", f"{kind}: {p} is gone"
            if sha256(f) != h:
                return "stale", f"{kind}: {p} changed"
    return _needs(r, edition, settings)


def _needs(r: dict, edition: str, settings: dict) -> tuple[str, str]:
    """Are the other results it used still there, up to date and the same?"""
    for k, h in r["needs"].items():
        mod, other = k.split("/")
        n = load(edition, mod, other)
        if n is None or state(edition, mod, other, settings)[0] != "done":
            return "stale", f"{k} must run first"
        if said(n) != h:
            return "stale", f"{k} gives another answer"
    return "done", ""


class Reads:
    """Logs the files this process reads: `shared` while a module sets up, then one sheet at a time."""

    now: "Reads | None" = None  # this process's log

    def __init__(self):
        self.on, self.seen, self.written, self.code = False, set(), set(), set()
        sys.addaudithook(self._hook)
        Reads.now = self

    def _hook(self, ev, a):
        if not self.on or ev != "open" or not a or not isinstance(a[0], (str, bytes, os.PathLike)):
            return
        p = os.path.realpath(os.fsdecode(a[0]))
        if any(c in (a[1] or "") for c in "wax+"):
            self.written.add(p)
        elif p not in self.written:
            self.seen.add(p)
        # a code file loaded by path is not in sys.modules under its name; its .pyc gives it away
        if p.endswith(".pyc") and "__pycache__" in p:
            p = p.replace("__pycache__/", "").split(".cpython")[0] + ".py"
        if p.endswith(".py") and os.path.isfile(p) and not machine_file(p) and rel(p) != p:
            self.code.add(p)

    def start(self):
        self.seen, self.written, self.on = set(), set(), True

    def stop(self) -> list[str]:
        self.on = False
        work = (
            os.path.realpath(os.path.expanduser("~/Work")) + os.sep
        )  # project files only: packages and system files are not data
        roots = tuple(os.path.realpath(r) + os.sep for r in {resolve("REPO"), resolve("MAIN"), str(ROOT.parent)})
        files = [
            p
            for p in sorted(self.seen)
            if os.path.isfile(p)
            and not machine_file(p)
            and not p.endswith((".py", "/.env"))
            and not p.startswith(os.path.realpath(ROOT) + os.sep)
            and "/.tile_cache/" not in p
        ]  # tiles: the cut holds their fingerprint
        if bad := outside([p for p in files if p.startswith(work) and not p.startswith(roots)]):
            raise RuntimeError(f"read {len(bad)} files outside the run's folders, first: {bad[0]}")
        return [p for p in files if p.startswith(roots)]


def local_code() -> set[str]:
    """Code files loaded now, the project's own only."""
    out = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if (
            f
            and f.endswith(".py")
            and os.path.isfile(f)
            and not machine_file(f)
            and rel(f := os.path.realpath(f)) != f
        ):
            out.add(f)
    return out


class Sheet:
    """What a module's `one(sheet)` is given: the id, its settings, the ids of the edition, and the other modules'
    results."""

    def __init__(self, edition: str, id: str, module: str, settings: dict, ids: list[str] = ()):
        self.edition, self.id, self.module, self._all, self.ids = edition, id, module, settings, list(ids)
        self.settings, self.needs = settings_of(settings, edition, module, id), {}

    def get(self, module: str, sheet: str | None = None) -> dict:
        """Another module's result, for this sheet or a named one. Recorded, so this sheet goes stale when that
        answer changes."""
        sheet = sheet or self.id
        log = Reads.now
        was = log.on if log else False
        if log:
            log.on = False  # checking that result opens its inputs; they are not this sheet's inputs
        try:
            return self._get(module, sheet)
        finally:
            if log:
                log.on = was

    def _get(self, module: str, sheet: str) -> dict:
        st, why = state(self.edition, module, sheet, self._all)
        if st != "done":
            raise Waiting(f"{module} is {st} for {sheet[:8]}" + (f" ({why})" if why else ""))
        r = load(self.edition, module, sheet)
        self.needs[f"{module}/{sheet}"] = said(r)
        return r


def save(s: Sheet, answer, declined: str | None, reads: list[str], code: set[str], seconds: float) -> dict:
    """Written whole or not at all, so a run can be stopped at any time."""
    packages = {
        n: sys.modules[n].__version__
        for n in ("numpy", "scipy", "PIL", "torch", "paddleocr")
        if hasattr(sys.modules.get(n), "__version__")
    }
    r = {
        "sheet": s.id,
        "module": s.module,
        "answer": answer,
        "declined": declined,
        "settings": s.settings,
        "needs": s.needs,
        "reads": {rel(p): sha256(Path(p)) for p in reads},
        "code": {rel(p): sha256(Path(p)) for p in sorted(code)},
        "python": {"version": sys.version.split()[0], **packages},
        "seconds": round(seconds, 2),
    }
    p = path(s.edition, s.module, s.id)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(r, indent=1, ensure_ascii=False))
    tmp.replace(p)
    _STATE.pop((s.edition, s.module, s.id), None)
    return r
