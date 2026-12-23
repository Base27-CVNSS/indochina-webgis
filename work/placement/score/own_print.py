"""Frames from the print against the reference run and the 428 run, double sheets (docs/research/double-print-build.md). Writes nothing.

    VMA_MAIN=... PYTHONPATH=work/placement python3 work/placement/score/own_print.py build|test"""
import json, statistics, sys
from collections import Counter
import numpy as np
from vma_place import own_print as O, store
from old_runner import route_325 as R
from vma_place.paths import REPO

part = sys.argv[1]; ids = json.loads((REPO / "work/placement/inputs/double-set-aside.json").read_text())[part]; runs = REPO / "work/placement/runs/indochine-100k"
rows = lambda n: {v["sheet"]: (k, v) for k, v in json.loads((runs / n / "indochine-100k-1st/routing.json").read_text())["rows"].items()}
ref, old = rows("2026-12-16-corpus-o"), rows("2026-12-18-clean-c"); A = R.sheets(); C = json.loads((REPO / "work/placement/inputs/catalogue-cells-1st.json").read_text())["cells"]
FIX = {} if "--old-reference" in sys.argv else json.loads((REPO / "work/placement/inputs/reference-corner-fixes.json").read_text())["sheets"]          # put right by blind clicks
corners = lambda f: {"NW": (f[0], f[3]), "NE": (f[1], f[3]), "SE": (f[1], f[2]), "SW": (f[0], f[2])}
n, how, why, far = Counter(), Counter(), Counter(), []
for i in ids:
    a = store.load("1st", "own_print", i)["answer"]; name = ref[i][0]; was = not old[i][1]["signals"]
    if a["signals"]:
        why.update(w.split(":")[0] for w in a["signals"]); n["lost"] += was; print(f"  person  {name:24}{i[:8]} {'was placed' if was else 'was not':11}", a["signals"]); continue
    f = a["frame"]["frame_km"]; n["placed"] += 1; n["gained"] += not was; how[a["how"].split(",")[0] + (" *" if ", one" in a["how"] else "")] += 1; g = (ref[i][1].get("frame") or {}).get("km")
    if a["how"].startswith("print against"): print(f"  filed elsewhere  {name:24}{i[:8]} print {f} catalogue {C[i]}")
    was_at = {c: v["new"] for c, v in A[i]["audit"].items() if v.get("ok") and v.get("new")} | {c: v["click"] for c, v in FIX.get(i, {}).items()}
    if not g or len(was_at) < 2: n["no reference"] += 1; continue
    k = sorted(was_at); q = {c: v["px"] for c, v in store.load("1st", "corners", i)["answer"].items()}; P = [q[c] for c in q]; m = lambda F, c: tuple(1000 * v for v in corners(F)[c])
    d = float(np.hypot(*(R.fit(P, [m(f, c) for c in q])(P) - R.fit([was_at[c] for c in k], [m(g, c) for c in k])(P)).T).max()); far.append((round(d), name, i[:8], "same frame" if max(abs(x - y) for x, y in zip(f, g)) < 1 else f"frame {f}, reference {g}", {c: round(float(np.hypot(*np.subtract(q[c], was_at[c]))), 1) if c in was_at else None for c in q}))
print(f"\n{part}: {len(ids)} sheets, placed {n['placed']}; the 428 run placed {sum(not old[i][1]['signals'] for i in ids)}; gained {n['gained']}, lost {n['lost']}"); print("how:", dict(how)); print("to a person:", dict(why))
print(f"against the reference run: {len(far)} scored, {sum(d[0] <= 100 for d in far)} within 100 m, median {statistics.median(d[0] for d in far)} m, {n['no reference']} without a reference"); print(*[f"  over: {d}" for d in sorted(far, reverse=True) if d[0] > 100], sep="\n")
