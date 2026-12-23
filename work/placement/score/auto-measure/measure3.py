"""RECORD ONLY (22 Dec 2026): run in the session scratchpad; its paths are that session's and are not rebuilt here. Its output is kept in this folder (measure5.json, annotations/, readings-5/). final_rerun.sh does not run it; to measure these records again, port it to automeasure.py.
Rivers and relief (auto-measure rule, unchanged) on the three degree-line placements of 22 Dec. Run from the vma-indochine root."""
import json, sys, types, random
import numpy as np
from pathlib import Path
from PIL import Image
from vma_place.grid import TO_DEGREES
from vma_place.shape import ORIGIN, SHIFT
S = Path("/private/tmp/claude-501/s/588801336522/scratchpad"); D3 = S / "dl3"
AM = types.ModuleType("am"); exec(''.join((S / "run/automeasure.py").read_text().splitlines(True)[:-2]), AM.__dict__)
R = json.loads((D3 / "three.json").read_text())
def ann(r):
    A = np.array(r["affine_half_px_to_km"]); full = r["full"]
    sel = {"Cao": [(153,343),(2248,343),(2248,3330),(153,3330)], "Tha": [(163,276),(3190,277),(3188,3180),(163,3180)], "Vie": [(150,262),(3685,262),(3670,4946),(150,4946)]}
    return A, full, sel
out = {}
for name, r in R.items():
    i = r["sheet"]; A = np.array(r["affine_half_px_to_km"]); full = r["full"]
    F = {"Cao": [(153,343),(2248,343),(2248,3330),(153,3330)], "Tha": [(163,276),(3190,277),(3188,3180),(163,3180)], "Vie": [(150,262),(3685,262),(3670,4946),(150,4946)]}[name[:3]]
    F = np.array(F, float); u, v = (a.ravel()[:, None] for a in np.meshgrid([0, .5, 1], [0, .5, 1]))
    P = (1-u)*(1-v)*F[0] + u*(1-v)*F[1] + u*v*F[2] + (1-u)*v*F[3]
    km = P @ A[:, :2].T + A[:, 2]; x = 1000*(km[:, 0] + ORIGIN[0]); y = 1000*(km[:, 1] + ORIGIN[1])
    lon, lat = TO_DEGREES.transform(x, y); lon = lon + SHIFT[0]/(111320*np.cos(np.radians(lat))); lat = lat + SHIFT[1]/110574
    im = Image.open(D3 / f"{i[:8]}.png"); w, h = round(im.width*full), round(im.height*full)
    pic = D3 / f"{i}.jpg"; pass
    a = {"items": [{"target": {"source": {"width": w, "height": h}, "selector": {"value": '<svg><polygon points="%s" /></svg>' % " ".join(f"{p:.0f},{q:.0f}" for p, q in F*full)}},
         "body": {"transformation": {"type": "thinPlateSpline"}, "features": [{"properties": {"resourceCoords": [round(float(p*full), 1), round(float(q*full), 1)]}, "geometry": {"coordinates": [round(float(lo), 7), round(float(la), 7)]}} for (p, q), lo, la in zip(P, lon, lat)]}}]}
    (D3 / f"{i}.ann.json").write_text(json.dumps(a))
    AM.setup(); AM.G["pics"][i] = str(pic)
    got = AM.one((i, a, ""))[2]; ed = "2nd"
    (D3 / f"{i}.read.json").write_text(json.dumps(got)); out[name] = i
    print(name, len(got), "squares", sum(bool(q["rivers"]) for q in got), "rivers", sum(bool(q["hills"]) for q in got), "hills", flush=True)
allg = AM.load(AM.OUT / "read") if hasattr(AM, "OUT") else AM.load(S / "run/am/read")
ed = AM.editions()
for name, i in out.items(): allg[i] = json.loads((D3 / f"{i}.read.json").read_text()); ed[i] = "2nd"
res = AM.measure(allg, ed)
for name, i in out.items(): out[name] = res.get(i); print(name, json.dumps(res.get(i), default=float)[:300])
(D3 / "measure3.json").write_text(json.dumps(out, default=float, indent=1))
