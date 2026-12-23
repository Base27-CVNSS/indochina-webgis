"""Print vote with GPU OCR vs CPU OCR (rule: docs/research/ocr-gpu-print-vote.md). python3 ocr_gpu_test.py"""
import functools, json, os, shutil, sys, time
sys.path.insert(0, "scripts/indochine100k"); sys.path.insert(0, "work/placement")
import cell_from_print_both as B
from old_runner import ocr as OC
SRC = B.O; T = B.W / "ocr-gpu-test"; T.mkdir(exist_ok=True)
for n in ("strips", "draw.json", "reads-test1.json", "reads-rest.json"):
    if not (T / n).exists(): os.symlink((SRC / n).resolve(), T / n)
B.O = T; OC.read = functools.partial(OC.read, device="colab", session="vmaocrgpu")
res = {}
for which in ("test1", "rest"):
    t = time.time(); B.ocr(which); B.score(which); dt = time.time() - t
    a = {r["sheet"]: r["answer"] for r in B.J(SRC / f"score-{which}.json")}; g = {r["sheet"]: (r["answer"], r["name"]) for r in B.J(T / f"score-{which}.json")}
    diff = [(n, a[s], x) for s, (x, n) in g.items() if a[s] != x]
    res[which] = dict(sheets=len(g), differ=len(diff), rows=diff, minutes=round(dt / 60, 1))
    print(which, res[which])
(T / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print("PASS" if all(r["differ"] == 0 for r in res.values()) else "FAIL")
