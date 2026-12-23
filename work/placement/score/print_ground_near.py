"""The 160 planted neighbor cells of the rule in docs/research/print-ground-2026-12-23.md: 40 placed sheets, each moved by one cell east, west, north and south.
Same draw, readings and support rule as print_ground.py; the witness is computed as in print_ground_fast.py. Run from the root, PYTHONPATH as print_ground.py: read | score."""
import json, sys
import numpy as np
import print_ground as G, print_ground_fast as F, automeasure as AM
DUP = "9c974b0b-bad6-4116-970d-625f2ce7d44a"; C = F.C; placed = {}
for s, e in C.items():
    if s == DUP: continue
    conf = []
    for x in e["candidates"]:
        p = G.OUT / "read" / f"{s}+c{x['k']}.json"; r = F.got.get(s) if x["same_as_published"] else (G.rd(p) if p.exists() else None)
        if r is None: continue
        ok, err, _, _ = F.ask(s, r)
        if ok and err <= G.CONFIRM_M and not any(G.same_frame(x["frame"], y["frame"]) for y in conf): conf.append(x)
    if len(conf) == 1 and not e["lost"]: placed[s] = dict(frame=conf[0]["frame"])
P = G.plants(C, placed); print("placed from print and ground", len(placed), "| planted", len(P), "on", len({p[0] for p in P}), "sheets")
if sys.argv[1] == "read":
    A = G.published(); AM.setup(); AM.run([(s, G.with_points(A[s], G.position(s, C[s]["edition"], f)), f"+{t}") for s, t, f in P], G.OUT / "plant")
else:
    n = G.rd("work/placement/inputs/sheet-names.json")["names"]; O = []
    for s, t, f in P:
        q = G.OUT / "plant" / f"{s}+{t}.json"; assert q.exists(), q
        ok, err, sup, tot = F.ask(s, G.rd(q)); O.append(dict(sheet=s, name=n[s], edge=C[s]["edge"], to=t, measured=ok, error_m=err, supported=sup, readings=tot, confirmed=bool(ok and err <= G.CONFIRM_M)))
    (G.OUT / "near-cells.json").write_text(json.dumps(O, indent=1)); sh = [o["supported"] / o["readings"] for o in O if o["readings"]]
    print("read", len(O), "| measurable", sum(o["measured"] for o in O), "| confirmed", sum(o["confirmed"] for o in O), "| no reading at all", sum(o["readings"] == 0 for o in O), "| supported share, median", round(float(np.median(sh)), 2), "largest", round(max(sh), 2)); print([o for o in O if o["measured"]])
