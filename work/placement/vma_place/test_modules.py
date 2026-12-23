"""Self-check of the store and the module runner, on two toy modules in a temporary folder.
python3 work/placement/vma_place/test_modules.py"""

import json, os, subprocess, sys, tempfile
from pathlib import Path

PKG = str(Path(__file__).resolve().parents[1])
DRIVER = """import os, sys; from pathlib import Path; from vma_place import modules
M = modules.Module; modules.MODULES = {"type": M("kind"), "first": M("first"), "all": M("whole", whole=True), "second": M("second"), "elsewhere": M("first", "odd")}; modules.EDITIONS = Path("ed"); modules.subprocess.call = lambda c, env=None: (os.environ.update(env or {}), modules.main(c[3:]))[1]; modules.PYTHON["odd"] = "/another/python"
sys.exit(modules.main(sys.argv[1:]))"""
FIRST = """from pathlib import Path
import importlib.util, helper
x = importlib.util.spec_from_file_location("odd", "by_path.py"); m = importlib.util.module_from_spec(x); x.loader.exec_module(m)
def setup(settings): Path("shared.txt").read_text()
def one(s):
    v = int(Path(f"in/{s.id}.txt").read_text())
    if v == 13: raise ValueError("thirteen")
    return (None, "too small") if v < 0 else (v // s.settings["by"], None)
"""
WHOLE = """def setup(settings): pass
def one(s): return max(s.get("first", i)["answer"] or 0 for i in s.ids), None
"""
SECOND = """def setup(settings): pass
def one(s): return [s.get("first")["answer"], s.get("first", "a")["answer"]], None
"""
with tempfile.TemporaryDirectory() as t:
    home = Path(t).resolve()
    w = home / "Work/repo"
    for d in ("in", "ed"):
        (w / d).mkdir(parents=True)
    (w / "first.py").write_text(FIRST)
    (w / "second.py").write_text(SECOND)
    (w / "helper.py").write_text("x = 1\n")
    (w / "by_path.py").write_text("y = 1\n")
    (w / "whole.py").write_text(WHOLE)
    (w / "shared.txt").write_text("s")
    ids = ["a", "b", "c"]
    (w / "kind.py").write_text(
        "from pathlib import Path\ndef setup(settings): pass\ndef one(s): return {'type': Path(f'in/{s.id}.type').read_text()}, None\n"
    )
    (w / "ids.json").write_text(json.dumps({"rows": [{"sheet": i} for i in ids]}))

    def settings(by, **kinds):
        (w / "ed/2nd.json").write_text(
            json.dumps(
                {
                    "sheets": "REPO/ids.json",
                    "modules": {"type": {}, "first": {}, "all": {}, "second": {}, "elsewhere": {}},
                }
            )
        )
        (w / "ed/types.json").write_text(
            json.dumps(
                {
                    "all": {"first": {"by": by}, "elsewhere": {"by": by}},
                    "types": {
                        k: {"first": {"by": kinds[k]}} if k in kinds else {} for k in ("single", "double", "odd")
                    },
                }
            )
        )

    def put(i, v):
        (w / f"in/{i}.txt").write_text(str(v))

    settings(10)
    for i, v in zip(ids, (10, 25, -1)):
        put(i, v)
    env = {**os.environ, "HOME": str(home), "VMA_REPO": str(w), "VMA_MAIN": str(w), "PYTHONPATH": f"{PKG}:{w}"}
    env.pop("VMA_RESULTS", None)

    def go(*a):
        r = subprocess.run([sys.executable, "-c", DRIVER, *a], cwd=w, env=env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def has(out, *want):
        for x in want:
            assert x in out[1], (x, out)

    out = go("run", "second")
    has(out, "3 waiting", "first is missing")
    assert out[0] == 3  # waiting is not success
    has(go("run", "first", "--sheets", "1"), "1 answered")  # stopped early ...
    has(
        go("run", "first", "--jobs", "2"), "1 done already", "1 answered", "1 declined"
    )  # ... and resumed, in two processes
    r = json.loads((w / "work/placement/results/2nd/first/c.json").read_text())
    assert r["declined"] == "too small" and set(r["reads"]) == {"REPO/in/c.txt", "REPO/shared.txt"}, r
    assert set(r["code"]) == {"REPO/first.py", "REPO/helper.py", "REPO/by_path.py"}, r["code"]
    has(go("run", "elsewhere"), "2 answered, 1 declined")  # another environment: started again once, not for ever
    has(go("run", "all"), "1 answered")
    has(go("run", "second"), "3 answered")
    has(go("run", "second"), "3 done already, 0 to run")
    put("b", 27)
    has(go("status"), "in/b.txt changed", "first/b must run first")
    has(go("run", "first"), "1 to run")
    has(go("run", "second"), "3 done already")  # 25 -> 27 gives the same answer: nothing after it reruns
    has(go("run", "all"), "1 done already")
    put("a", 90)
    go("run", "first")
    has(go("run", "all"), "1 to run")
    has(go("run", "second"), "3 to run", "3 answered")  # every sheet used sheet a
    assert json.loads((w / "work/placement/results/2nd/second/b.json").read_text())["answer"] == [2, 9]
    (w / "helper.py").write_text("x = 2\n")
    has(go("run", "first"), "3 to run")  # code it imports
    settings(5)
    has(go("run", "first"), "3 to run")  # settings
    for i, k in zip(ids, ("single", "odd", "double")):
        (w / f"in/{i}.type").write_text(k)
    settings(5, odd=9)
    has(go("run", "first"), "3 waiting", "type is missing")  # a type has its own value: the type must be known first
    go("run", "type")
    has(go("run", "first"), "2 done already, 1 to run")  # only the odd sheet reruns
    assert json.loads((w / "work/placement/results/2nd/first/b.json").read_text())["settings"] == {"by": 9}
    (w / "in/c.type").write_text("odd")
    go("run", "type")
    has(go("run", "first"), "1 to run")
    has(go("run", "first", "--type", "odd"), "2 sheets, 2 done already")
    put("b", 13)
    out = go("run", "first")
    has(out, "1 error", "thirteen")
    assert out[0] == 1
    has(go("run", "first"), "1 to run")  # an error is not saved as a result
    # a person's answer on a finished run: only what follows from it reruns, what comes from all sheets stays, the run is untouched
    put("b", 30)
    for m in ("first", "all", "second"):
        go("run", m)
    run = w / "work/placement/results"
    before = {f: f.read_text() for f in run.rglob("*.json")}
    layer = w / "layer/2nd/first"
    layer.mkdir(parents=True)
    old = json.loads((run / "2nd/first/b.json").read_text())
    (layer / "b.json").write_text(json.dumps({**old, "answer": 99, "reads": {}, "code": {}, "needs": {}}))
    env.update(VMA_RESULTS=str(w / "layer"), VMA_RESULTS_UNDER=str(run))
    has(go("run", "all"), "1 done already")
    has(go("run", "second"), "2 done already, 1 to run", "1 answered")
    assert json.loads((w / "layer/2nd/second/b.json").read_text())["answer"][0] == 99
    assert before == {f: f.read_text() for f in run.rglob("*.json")}
    del env["VMA_RESULTS"], env["VMA_RESULTS_UNDER"]
    (home / "Work/other.txt").write_text("z")
    (w / "first.py").write_text("def setup(s): pass\ndef one(s): return open('../other.txt').read(), None\n")
    has(go("run", "first"), "outside the run's folders", "3 error")
sys.path.insert(0, PKG)
from vma_place.modules import worst

assert [worst(c) for c in ([0, 0], [0, 3], [-9, 0], [3, 1])] == [0, 3, 1, 1]  # -9: killed
print(
    "test_modules.py ok: resume, skip, stale by file, code, settings and other sheets, settings by type, same answer stops, errors not saved, outside read stops"
)
