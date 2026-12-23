"""Figure 1 panel 2: today's water (red) over a well-surveyed second-edition sheet, placed without and with the
514 m correction. Local data only. PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/fig1_origin_panel.py [name]"""
import json, sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
import river_sweep as S
RC, B, RT = S.RC, S.B, S.RT
res = json.loads((RC.W / "sweep.json").read_text()); L, lines, box, pics = S.load()
lab = {r["sheet"]: r for r in __import__("csv").DictReader(open(RC.W / "labels-2nd.csv"))}
C = np.array([514.0, -27.0])
cand = [r for r in res if r["ed"] == "2nd" and r.get("off", 9e9) <= 60 and lab.get(r["sheet"], {}).get("survey") == "ground survey"]
if len(sys.argv) > 1: cand = [r for r in res if r["name"] == sys.argv[1]]
best = None
for r in cand:
    sid = r["sheet"]; ann = L["2nd"]["ann"][sid]
    blue, inside, (x0, y1) = RC.on_ground(ann, pics[sid])
    fine = np.where(inside, np.clip(blue - ndi.gaussian_filter(blue, S.ST["detail"]), 0, None), 0)
    ref = RC.draw_lines(lines, box, (x0, y1), blue.shape)[RC.R:-RC.R, RC.R:-RC.R]
    hit = ndi.uniform_filter(((fine > .03) & (ndi.maximum_filter(ref, 5) > 0)).astype(np.float32), int(5000 / RC.CELL))
    k = np.unravel_index(hit.argmax(), hit.shape)
    if best is None or hit[k] > best[0]: best = (hit[k], r, k, blue.shape, (x0, y1))
_, r, (cy, cx), shape, (x0, y1) = best; sid = r["sheet"]; ann = L["2nd"]["ann"][sid]; h = int(2500 / RC.CELL)
print(r["name"], r.get("off"), sid)
item = ann["items"][0]; warp = B.warp(ann); full = item["target"]["source"]["width"]
im = Image.open(pics[sid]).convert("RGB"); s = im.width / full; a = np.asarray(im)
gx, gy = np.meshgrid(x0 + RC.CELL * np.arange(cx - h, cx + h, 1 / 3), y1 - RC.CELL * np.arange(cy - h, cy + h, 1 / 3))
u, v = np.meshgrid(np.linspace(0, full, 12), np.linspace(0, item["target"]["source"]["height"], 12))
px = np.stack([u.ravel(), v.ravel()], 1); xy = RT.bonne(warp(px)); mid, sc = xy.mean(0), 2e4
back = np.linalg.lstsq(RC.terms((xy - mid) / sc), px, rcond=None)[0]
q = RC.terms((np.stack([gx.ravel(), gy.ravel()], 1) - mid) / sc) @ back
rgb = np.stack([ndi.map_coordinates(a[..., c], [q[:, 1] * s, q[:, 0] * s], order=1, mode="constant", cval=255).reshape(gx.shape) for c in range(3)], 2).astype(np.uint8)
out = []
for move in (C, np.zeros(2)):       # without the correction the sheet sits 514 m west, so on the scan the ground lies 514 m east
    p = Image.fromarray(rgb); d = ImageDraw.Draw(p)
    near = np.where((box[:, 0] < gx.max() + 4000) & (box[:, 2] > gx.min() - 4000) & (box[:, 1] < gy.max() + 4000) & (box[:, 3] > gy.min() - 4000))[0]
    for i in near:
        d.line([(float((x - gx[0, 0]) / RC.CELL * 3), float((gy[0, 0] - y) / RC.CELL * 3)) for x, y in lines[i] + move], fill=(220, 0, 0), width=2)
    out.append(p)
w, hh = out[0].size; both = Image.new("RGB", (w * 2 + 30, hh), (0, 0, 0)); both.paste(out[0], (0, 0)); both.paste(out[1], (w + 30, 0))
both.save("docs/paper-placement/figures/fig1-origin-case.jpg", quality=90); json.dump(dict(name=r["name"], sheet=sid, off=r.get("off")), open("docs/paper-placement/figures/fig1-origin-case.json", "w"))
