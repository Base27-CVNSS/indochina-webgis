"""RECORD ONLY (22 Dec 2026): run in the session scratchpad; its paths are that session's and are not rebuilt here. Its output is kept in this folder (measure5.json, annotations/, readings-5/). final_rerun.sh does not run it; to measure these records again, port it to automeasure.py.
Auto-measure (rule unchanged) on Ke-Bang (W) and Muong Hun Xieng Hung (W), placed by a look in their printed cells on 22 Dec, with the trial's corners and the published position step (final.tied)."""
import json, types
from pathlib import Path
from vma_place.final import tied
from vma_place.shape import CORNERS
S = Path("/private/tmp/claude-501/s/588801336522/scratchpad"); D3 = S / "dl3"; T = S / "run/wt/work/placement/runs/all-581-trial"
AM = types.ModuleType("am"); exec(''.join((S / "run/automeasure.py").read_text().splitlines(True)[:-2]), AM.__dict__)
SHOWN = {"9c974b0b-bad6-4116-970d-625f2ce7d44a": [37.5, 75.0, 0.0, 50.0], "6b244862-b9c0-4d3c-af24-89f101c50665": [-375.0, -337.5, 500.0, 550.0]}
AM.setup(); allg = AM.load(AM.OUT / "read"); ed = AM.editions(); new = {}
for i, f in SHOWN.items():
    c = json.loads((T / "results/1st/corners" / f"{i}.json").read_text())["answer"]; q = {k: c[k]["px"] for k in CORNERS}
    g = tied(q, f); info = json.loads((S / "run/wt/work/indochine-100k/corner-finder/img" / f"{i}.info.json").read_text()) if (S / "run/wt/work/indochine-100k/corner-finder/img" / f"{i}.info.json").exists() else None
    from PIL import Image
    a = {"items": [{"target": {"source": {"width": info["width"], "height": info["height"]}, "selector": {"value": '<svg><polygon points="%s" /></svg>' % " ".join(f"{x:.0f},{y:.0f}" for x, y in (q[k] for k in CORNERS))}},
         "body": {"transformation": {"type": "thinPlateSpline"}, "features": [{"properties": {"resourceCoords": p["pixel"]}, "geometry": {"coordinates": p["lonlat"]}} for p in g]}}]}
    (D3 / f"{i}.ann.json").write_text(json.dumps(a)); AM.G["pics"][i] = str(D3 / f"{i}.jpg")
    got = AM.one((i, a, ""))[2]; (D3 / f"{i}.read.json").write_text(json.dumps(got)); allg[i] = got; ed[i] = "1st"; new[i] = len(got)
    print(i[:8], len(got), "squares", sum(bool(x["rivers"]) for x in got), "rivers", sum(bool(x["hills"]) for x in got), "hills", flush=True)
for n in ("01b90431-935e-403a-ac26-e4922dd0dfb5", "a2aef484-09ab-4bee-9be9-bcfbc44d8501", "8553f73b-a048-4aae-8dab-c13de11b1a12"):
    allg[n] = json.loads((D3 / f"{n}.read.json").read_text()); ed[n] = "2nd"
res = AM.measure(allg, ed)
out = {i: res.get(i) for i in [*SHOWN, "01b90431-935e-403a-ac26-e4922dd0dfb5", "a2aef484-09ab-4bee-9be9-bcfbc44d8501", "8553f73b-a048-4aae-8dab-c13de11b1a12"]}
for i, r in out.items(): print(i[:8], {k: r.get(k) for k in ("readings", "supported", "measured", "error_m", "vector")})
(D3 / "measure5.json").write_text(json.dumps(out, default=float, indent=1))
