"""Tests of the frame fix (rule: docs/research/frame-fix.md) on the sheets placed in run c.

    PYTHONPATH=work/placement python3 work/placement/score/frame_fix.py"""

import json, math, random, statistics as st
from pathlib import Path
from vma_place.frame_fix import ORDER, fix, fourth
from vma_place.paths import REPO

R, A = REPO / "work/placement/runs/modules-2026-12-21-c/results", REPO / "work/placement/runs/modules-2026-12-21-a/results"
rd = lambda p: json.loads(Path(p).read_text())


def placed():
    for ed in ("1st", "2nd"):
        for p in sorted((R / ed / "verdict").glob("*.json")):
            if not rd(p)["declined"]:
                yield ed, p.stem, {c: v["px"] for c, v in rd(A / ed / "corners" / p.name)["answer"].items()}


def main():
    S = list(placed()); M = 8.47 / 1000  # km per px, for reporting
    d = [math.dist(fourth(q, k), q[k]) for _, _, q in S for k in ORDER]
    within = sum(x <= 12 for x in d) / len(d)
    print(f"1. hide one: {len(d)} corners, {100 * within:.1f}% within 12 px (100 m), median {st.median(d):.1f} px = {st.median(d) * 8.47:.0f} m, worst {max(d):.0f} px")
    print("   mark: 99% within 100 m and median within 30 m ->", "met" if within >= 0.99 and st.median(d) * 8.47 <= 30 else "MISSED")
    rng = random.Random(20261236); ok2 = True
    for shift in (30, 60, 120, 300):
        right = wrong = declined = 0
        for ed, i, q in S:
            k = rng.choice(ORDER); a = rng.uniform(0, 2 * math.pi); bad = {**q, k: [q[k][0] + shift * math.cos(a), q[k][1] + shift * math.sin(a)]}
            g, moved, why = fix(bad)
            if moved is None: declined += 1
            elif moved == k and math.dist(g[k], q[k]) <= 12: right += 1
            else: wrong += 1
        n = len(S); need = 0.95 if shift == 30 else 0.99
        good = right / n >= need and wrong / n <= 0.005; ok2 &= wrong / n <= 0.005
        print(f"2. planted {shift:3} px: put back {right}/{n} ({100 * right / n:.1f}%), declined {declined}, wrong corner or place {wrong} ({100 * wrong / n:.1f}%) -> {'met' if good else 'MISSED'}")
    print("   never a good corner moved (all sizes):", "met" if ok2 else "MISSED")


if __name__ == "__main__":
    main()
