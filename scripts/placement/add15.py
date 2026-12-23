"""Add the 15 site records outside the 566 to the inputs of the trial worktree (cwd = worktree). Writes only there."""
import json, sys, os
from pathlib import Path
S = Path(sys.argv[1]); W = Path.cwd(); assert "scratchpad" in str(W), W
site = {r["id"]: r for r in json.loads((S / "site581.json").read_text())}
new = [x["id"] for x in json.loads((S / "list14.json").read_text())]
raw = json.loads((S / "cells581.json").read_text())["raw"]; cell = json.loads((S / "cells581-snap.json").read_text())
I = W / "work/placement/inputs"; rd = lambda p: json.loads(Path(p).read_text())
def put(p, f):
    d = rd(p); f(d); Path(p).write_text(json.dumps(d, indent=1, ensure_ascii=False))
put(I / "sheet-names.json", lambda d: d["names"].update({i: site[i]["name"] for i in new}))
one = [i for i in new if site[i]["ed"] == "1st"]; two = [i for i in new if site[i]["ed"] == "2nd"]
put(I / "sheets-1st.json", lambda d: d["rows"].extend({"sheet": i} for i in one))
put(I / "catalogue-cells-1st.json", lambda d: d["cells"].update({i: cell[i] for i in one}))
put(I / "catalogue-cells-2nd.json", lambda d: d["cells"].update({i: cell[i] for i in two}))
def g561(d):
    for i in two:
        x0, x1, y0, y1 = raw[i]; c = cell[i]; w, h = x1 - x0, y1 - y0
        std = abs(w - 37.5) < 0.5 and abs(h - 50) < 0.5
        d["rows"].append({"width_km": round(w, 2), "height_km": round(h, 2), "standard_size": std, "centre_off_km": [round((x0 + x1 - c[0] - c[1]) / 2, 3), round((y0 + y1 - c[2] - c[3]) / 2, 3)],
                          "x_left": c[0] + 700, "y_bottom": c[2] + 1000, "sheet": i, "name": site[i]["name"], "on_lattice": std})
put(W / "work/indochine-100k/grid-cells-561.json", g561)
sys.path.insert(0, str(W / "scripts/indochine100k")); import indochine100k_georef as ig
rec = ig.catalogue(); boxes = {}
for i in two:
    b, err = ig.record_box(site[i], rec)
    if err:      # the catalogue's own edges, without the check of a standard span that refused them
        u = rec[str(site[i]["extra_metadata"]["cartomundi_fkeys"][0])]["unimarc"]; v = {s: ig.unimarc(u.get(s)) for s in "wens"}
        b = {"west": v["w"], "east": v["e"], "north": v["n"], "south": v["s"]}; print("box as cataloged:", site[i]["name"], err)
    boxes[i] = {k: (b[k] - ig.PARIS) / ig.GRADE if k in ("west", "east") else b[k] / ig.GRADE for k in ("west", "east", "north", "south")}
put(I / "record-boxes-2nd.json", lambda d: d["sheets"].update(boxes))
print("added", len(one), "1st,", len(two), "2nd;", len(boxes), "record boxes")
