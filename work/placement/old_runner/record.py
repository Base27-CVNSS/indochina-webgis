"""The run record: what went in, what came out, which gates passed. `verify` reruns every scorer and compares.

A gate is registered with the scorer that produced its numbers (module:function and its keyword arguments). verify
imports and calls it again and fails on any difference: the paper quotes only numbers verify reproduces."""
from __future__ import annotations
import datetime, hashlib, importlib, json, subprocess
from pathlib import Path
from vma_place.paths import rel, resolve


_SEEN: dict = {}


def sha256(path: Path) -> str:
    """Hashed once per process while size and mtime stay the same (a cache hit used to hash every file twice)."""
    import os
    st = os.stat(path); k = (os.path.realpath(path), st.st_size, st.st_mtime_ns)
    if k not in _SEEN: _SEEN[k] = _sha256(path)
    return _SEEN[k]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def code_commit() -> str:
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=Path(__file__).parent).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "."], capture_output=True, text=True,
                               cwd=Path(__file__).parent).stdout.strip()
        return (sha + ("+dirty" if dirty else "")) if sha else "unknown (not a git checkout; see environment.pipeline_files_sha256)"
    except OSError:
        return "unknown"


class Run:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / "manifest.json"
        self.m = json.loads(self.path.read_text()) if self.path.exists() else {
            "created": datetime.datetime.now().isoformat(timespec="seconds"), "inputs": {}, "outputs": {}, "gates": {}}

    def save(self):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.m, indent=1, ensure_ascii=False))
        tmp.replace(self.path)

    def record_environment(self):
        """What this run ran on (consolidation-2026-12-17.md K9): start mode, code commit, the hash of the code index, and `pip freeze` of
        every Python environment the stages use (saved as environments/<name>-freeze.txt in the run folder)."""
        import os, platform, sys
        from vma_place.paths import PYTHON
        here = Path(__file__).resolve().parents[1]
        env = {"start": os.environ.get("VMA_START", "saved"), "code": code_commit(), "host": platform.platform(),
               "pipeline_files_sha256": sha256(here / "pipeline-files.json") if (here / "pipeline-files.json").exists() else None, "python": {}}
        d = self.root / "environments"; d.mkdir(exist_ok=True)
        for name, exe in sorted(PYTHON.items()):
            if not Path(exe).exists(): continue
            try:
                v = subprocess.run([exe, "-V"], capture_output=True, text=True, timeout=60).stdout.strip()
                r = subprocess.run([exe, "-m", "pip", "freeze"], capture_output=True, text=True, timeout=180)
                txt = r.stdout if r.returncode == 0 else f"pip freeze failed: {r.stderr.strip()[-300:]}\n"
            except (OSError, subprocess.TimeoutExpired) as e:
                v, txt = "unknown", f"pip freeze failed: {e}\n"
            (d / f"{name}-freeze.txt").write_text(txt)
            env["python"][name] = {"exe": exe, "version": v, "packages": len(txt.splitlines()), "freeze_sha256": hashlib.sha256(txt.encode()).hexdigest()}
        self.m["environment"] = env

    def add_input(self, path: Path, role: str):
        self.m["inputs"][role] = {"path": rel(path), "sha256": sha256(Path(path))}

    def add_output(self, path: Path, stage: str, component: str, version: str):
        self.m["outputs"][rel(path)] = {"stage": stage, "component": component, "version": version,
                                        "sha256": sha256(Path(path))}

    def gate(self, name: str, rule: Path, scorer: str, kwargs: dict, result: dict, component: str, version: str):
        """result must hold 'verdict' ('pass' / 'fail' / other) and the numbers the verdict rests on."""
        self.m["gates"][name] = {"rule": rel(Path(resolve(str(rule)))), "rule_sha256": sha256(Path(resolve(str(rule)))), "scorer": scorer, "kwargs": kwargs,
                                 "result": result, "component": component, "version": version, "code": code_commit(),
                                 "at": datetime.datetime.now().isoformat(timespec="seconds")}


def call(scorer: str, kwargs: dict) -> dict:
    mod, fn = scorer.split(":")
    return getattr(importlib.import_module(mod), fn)(**kwargs)


def verify(run_root: Path) -> list[str]:
    """Every input unchanged, every rule unchanged, every gate's numbers reproduced. Returns the problems (empty = ok)."""
    r = Run(run_root)
    bad = []
    for role, v in r.m["inputs"].items():
        p = Path(resolve(v["path"]))
        if not p.exists() or sha256(p) != v["sha256"]:
            bad.append(f"input changed or missing: {role} {p}")
    for name, g in r.m["gates"].items():
        if sha256(Path(resolve(g["rule"]))) != g["rule_sha256"]:
            bad.append(f"rule changed after the gate ran: {name}")
        again = call(g["scorer"], g["kwargs"])
        if json.dumps(again, sort_keys=True) != json.dumps(g["result"], sort_keys=True):
            bad.append(f"gate not reproduced: {name}")
    return bad
