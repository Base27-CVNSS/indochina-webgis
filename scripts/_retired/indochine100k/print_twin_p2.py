"""Rule P2 (docs/research/print-decides.md): the twin check applied around the print-vote cell, for 1st-edition S19 sheets."""
import json, sys
sys.path.insert(0, "scripts/indochine100k"); sys.path.insert(0, "work/placement")
from old_runner import route_325 as RR
J = lambda p: json.load(open(p)); W = "work/indochine-100k/"; RUN = "work/placement/runs/indochine-100k/2026-12-16-corpus-o/"
T = J(W + "twin-check-325.json"); PC = J(W + "print-cell-325.json"); S = RR.sheets(); F = RR.TWIN_FLOOR
HARD = {"S3", "S6", "S10", "S11b", "S12", "S14", "S16"}
r = J(RUN + "indochine-100k-1st/routing.json"); byname = {v["name"]: k for k, v in S.items()}
for n, v in r["to_person"].items():
    sig = {x.split()[0] for x in v["signals"]}
    if "S19" not in sig or sig & HARD: continue
    s = byname[n]; a = PC[s]["answer"]; c = [S[s]["record_nw"][0], S[s]["record_nw"][1] - 50]
    i, j = round((a[0] - c[0]) / 37.5), round((a[1] - c[1]) / 50); key = f"{i},{j}"
    sc = {k: x["score"] for k, x in T[n]["cands"].items() if x["score"] is not None}
    if key not in sc: print(f"{n:22s} print offset {key}: no twin score there -> no verdict"); continue
    nbs = [f"{p},{q}" for p in (i - 1, i, i + 1) for q in (j - 1, j, j + 1) if (p, q) != (i, j) and f"{p},{q}" in sc]
    own = sc[key]; ok = own >= F and len(nbs) >= 5 and all(own > sc[k] for k in nbs)
    print(f"{n:22s} print offset {key}: twin score {own:.4f} (floor {F}), catalogue cell {sc.get('0,0')}, best neighbour {max(sc[k] for k in nbs):.4f} of {len(nbs)} -> {'CONFIRM: place at print cell' if ok else 'no'}")
