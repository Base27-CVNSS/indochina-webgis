"""Test of the second look, then the sheets it is for (rule: docs/research/second-look.md).

    VMA_MAIN=... PYTHONPATH=work/placement TRAIN_PYTHON work/placement/score/second_look.py test [SHARD OF] | use
The test takes about 12 min in one process: run it as `test 0 4` ... `test 3 4` side by side; the draw is the same."""

import json, math, random, sys
from collections import Counter
from pathlib import Path
from vma_place import net_corners
from vma_place.paths import REPO
from vma_place.second_look import second_look
from vma_place.shape import uneven

RUNS = REPO / "work/placement/runs"; D, A = RUNS / "modules-2026-12-21-d", RUNS / "modules-2026-12-21-a"
rd = lambda p: json.loads(Path(p).read_text()); NAME = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]
SG = rd(D / "scan-groups.json"); net_corners.setup({"folds": str(A / "rough-corners.json")})


def load(ed, i): return rd(A / "results" / ed / "cut" / f"{i}.json")["answer"]["scan"], rd(A / "results" / ed / "corners" / f"{i}.json")["answer"]


def main(what, shard=0, of=1):
    rng = random.Random(20261237); n = Counter(); out = {}; drawn = 0
    for key in sorted(SG["sheets"]):
        ed, i = key.split("/"); scan, found = load(ed, i); fold = net_corners.FOLD[i]
        if what == "test":
            q = {c: v["px"] for c, v in found.items()}
            if rd(D / "results" / ed / "verdict" / f"{i}.json")["declined"] or any(v["why"].startswith("none") for v in found.values()) or uneven(q, .0045, .01): continue
            k = rng.choice(sorted(found)); a, d = rng.uniform(0, 2 * math.pi), rng.uniform(300, 900)
            drawn += 1
            if drawn % of != shard: continue
            bad = {**found, k: {"px": [q[k][0] + d * math.cos(a), q[k][1] + d * math.sin(a)], "why": found[k]["why"]}}
            got, said = second_look(i, scan, bad, SG["groups"], fold)
            moved = next((c for c in found if got[c]["px"] != bad[c]["px"]), None) if got else None
            r = "declined" if not got else "back" if moved == k and math.dist(got[k]["px"], q[k]) <= 12 else "WRONG"
            n[r] += 1; n["tiles not saved"] += r == "declined" and any("tiles" in s for s in said)
            if r != "back": print(r, ed, NAME[i], k, said, flush=True)
        elif SG["sheets"][key]["size"] == "corners not a rectangle":
            got, said = second_look(i, scan, found, SG["groups"], fold); n["changed" if got else "same"] += 1; out[key] = got
            print("CHANGED" if got else "same   ", ed, NAME[i], said, flush=True)
    print(dict(n)); total = n["back"] + n["declined"] + n["WRONG"]
    if what == "test": print(f"put back {100 * n['back'] / total:.1f}% of {total} (line 90%), wrong {100 * n['WRONG'] / total:.2f}% (line 0.5%)")
    else: (D / "second-look.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__": main(sys.argv[1], *map(int, sys.argv[2:]))
