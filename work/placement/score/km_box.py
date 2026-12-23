"""The km box against Tuệ's corner clicks, rounds 1 to 4, double sheets (docs/research/km-box-corner.md). Writes nothing.

    VMA_RESULTS=trial folder VMA_TYPES=trial settings PYTHONPATH=work/placement python3 work/placement/score/km_box.py <results folder of the line finder>"""
import json, math, statistics, sys
from pathlib import Path
from vma_place import modules, store
from vma_place.paths import W

L = lambda m, i: store.load("2nd", m, i)["answer"]; ids = modules.sheets(modules.edition("2nd"), None); double = {i for i in ids if L("type", i)["type"] == "double"}; truth = {}
for r in ("", "-r2", "-r3", "-r4"):
    draw, ans = (json.loads((W / f"corner-clicks-561{r}-{k}.json").read_text()) for k in ("draw", "answers"))
    for w in draw["windows"]:
        a = ans.get(str(w["i"]))
        if a and a["status"] == "click" and not w.get("repeat") and w["sheet"] in double: truth.setdefault((w["sheet"], w["corner"]), (w["x0"] + a["x"], w["y0"] + a["y"]))
box = {(i, c): v["px"] for i in double for c, v in L("km_box", i).items() if v}; saved = json.loads((W / "corners-refined-all-561.json").read_text())
lines = {i: json.loads((Path(sys.argv[1]) / f"2nd/corners/{i}.json").read_text())["answer"] for i in double}; put = lambda d: {(i, c): v["px"] for i in double for c, v in d(i).items() if not str(v["why"]).startswith("none")}
F = {"saved": put(lambda i: saved[i]), "lines": put(lambda i: lines[i]), "network": put(lambda i: L("corners", i))}; D = lambda a, b: math.dist(a, b)
e = [D(box[k], t) for k, t in truth.items() if k in box]; n = sum(x <= 12 for x in e)
print(f"clicked corners of double sheets {len(truth)} on {len({k[0] for k in truth})} sheets; the box answers {len(e)}"); print(f"1. right: {n} of {len(e)} = {n / len(e):.1%}, median {statistics.median(e):.1f} px -> {'PASS' if n >= .95 * len(e) else 'FAIL'}")
for k, t in truth.items():
    if k in box and D(box[k], t) > 12: print("   wrong:", L("place", k[0])["name"], k[1], round(D(box[k], t)), "px", L("km_box", k[0])[k[1]]["texts"])
wrong = {(f, k) for f in ("saved", "lines") for k, t in truth.items() if k in F[f] and D(F[f][k], t) > 12}; seen = {(f, k) for f, k in wrong if k in box}; hit = {(f, k) for f, k in seen if D(F[f][k], box[k]) > 12}
print(f"2. wrong corners of the saved set and the line finder: {len(wrong)} ({len({k for _, k in wrong})} different places); box answers {len(seen)}, disagrees on {len(hit)} -> {'PASS' if len(hit) >= .9 * len(seen) else 'FAIL'}")
good = [k for k, t in truth.items() if k in F["network"] and D(F["network"][k], t) <= 12 and k in box]; cry = [k for k in good if D(F["network"][k], box[k]) > 12]
print(f"3. right network corners where the box answers: {len(good)}; box disagrees on {len(cry)} -> {'PASS' if len(cry) <= .05 * len(good) else 'FAIL'}")
bad = [k for k, t in truth.items() if k in F["network"] and D(F["network"][k], t) > 12]; print("   wrong network corners:", [(L("place", i)["name"], c, "box: " + ("no answer" if (i, c) not in box else "disagrees" if D(F["network"][i, c], box[i, c]) > 12 else "agrees")) for i, c in bad])
print("\nall double sheets, not a test:"); off = {}
for i in double:
    a = [(i, c) for c in ("NW", "NE", "SE", "SW") if (i, c) in box]; b = [c for _, c in a if (i, c) in F["network"] and D(F["network"][i, c], box[i, c]) > 12]; off.setdefault(("placed" if not L("decide", i)["signals"] else "person", len(a)), []).append(b)
    if b: print("  disagrees:", L("place", i)["name"], [(c, round(D(F["network"][i, c], box[i, c])), L("km_box", i)[c]["texts"]) for c in b], L("decide", i)["signals"] or "placed")
print("  corners answered", len(box), "of", 4 * len(double)); print("  sheets by outcome and corners answered:", {k: len(v) for k, v in sorted(off.items())})
