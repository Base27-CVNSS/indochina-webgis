"""Provisional against other 2nd-edition sheets on the blind points (development; docs/research/provisional.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/provisional.py"""
import json
import numpy as np
from scipy.stats import fisher_exact
import accuracy_all as AA, click_referee as CR

C = json.loads((AA.ROOT / "scout-cards-561.json").read_text()); gone = AA.wrong | AA.opened
names = [n for (e, s), n in AA.pub.items() if e == "2nd"]
print("public sheets", len(names), "no card", sum(n not in C for n in names), "provisional", sum(bool(C.get(n, {}).get("provisional_edition")) for n in names))
for label, F in (("random samples", ("blind-561", "blind-print")), ("all clicked", CR.FOLDERS)):
    P = AA.points(F)
    for ver, drop in (("as scored", set()), ("without doubted", gone)):
        g = {True: [], False: []}
        for (e, s), ps in P.items():
            v = np.array([p[1:] for p in ps if p not in drop], float); c = C.get(AA.pub[(e, s)])
            if e == "2nd" and c and len(v) > 1: g[bool(c["provisional_edition"])].append((float(np.median(np.hypot(*v.T))), v.mean(0), float(np.sqrt(((v - v.mean(0)) ** 2).sum() / (len(v) - 1)))))
        t = [[sum(x[0] > 600 for x in g[k]), sum(x[0] <= 600 for x in g[k])] for k in (True, False)]
        print(label, "|", ver, "|", *[f"{'prov' if k else 'other'}: {len(g[k])} sheets, median {np.median([x[0] for x in g[k]]):.0f} m, over 600 {sum(x[0] > 600 for x in g[k])}, middle shift {np.round(np.median([x[1] for x in g[k]], 0)).astype(int).tolist()}, spread {np.median([x[2] for x in g[k]]):.0f};" for k in (True, False)], "Fisher p", round(float(fisher_exact(t)[1]), 4))
        if label == "all clicked" and ver != "as scored":
            b = [x for x in g[True] if x[0] > 600]; print("bad provisional", len(b), "spread under half the mean shift", sum(x[2] < .5 * np.hypot(*x[1]) for x in b))
