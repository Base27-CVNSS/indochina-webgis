"""Figure 1 panels 2 and 3: today's water (OpenStreetMap) over a scan, before and after a move. Thick magenta line with a
white edge; the square is kept inside the neatline. Local data only.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/fig1_panels.py"""
import json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
import river_sweep as S
RC, B, RT = S.RC, S.B, S.RT
res = {r["name"]: r for r in json.loads((RC.W / "sweep.json").read_text())}; L, lines, box, pics = S.load()
OUT = "docs/paper-placement/figures/"

def render(name, moves, half_m, lock_to):
    r = res[name]; sid = r["sheet"]; ann = L["2nd"]["ann"][sid]
    blue, inside, (x0, y1) = RC.on_ground(ann, pics[sid]); h = int(half_m / RC.CELL)
    fine = np.where(inside, np.clip(blue - ndi.gaussian_filter(blue, S.ST["detail"]), 0, None), 0)
    ref = RC.draw_lines([l + lock_to for l in lines], box, (x0, y1), blue.shape)[RC.R:-RC.R, RC.R:-RC.R]
    hit = ndi.uniform_filter(((fine > .03) & (ndi.maximum_filter(ref, 5) > 0)).astype(np.float32), 2 * h)
    deep = ndi.binary_erosion(inside, iterations=h + 2)            # the whole square lies inside the map frame
    cy, cx = np.unravel_index(np.where(deep, hit, -1).argmax(), hit.shape)
    item = ann["items"][0]; warp = B.warp(ann); full = item["target"]["source"]["width"]
    im = Image.open(pics[sid]).convert("RGB"); s = im.width / full; a = np.asarray(im)
    gx, gy = np.meshgrid(x0 + RC.CELL * np.arange(cx - h, cx + h, 1 / 3), y1 - RC.CELL * np.arange(cy - h, cy + h, 1 / 3))
    u, v = np.meshgrid(np.linspace(0, full, 12), np.linspace(0, item["target"]["source"]["height"], 12))
    px = np.stack([u.ravel(), v.ravel()], 1); xy = RT.bonne(warp(px)); mid, sc = xy.mean(0), 2e4
    back = np.linalg.lstsq(RC.terms((xy - mid) / sc), px, rcond=None)[0]
    q = RC.terms((np.stack([gx.ravel(), gy.ravel()], 1) - mid) / sc) @ back
    rgb = np.stack([ndi.map_coordinates(a[..., c], [q[:, 1] * s, q[:, 0] * s], order=1, mode="constant", cval=255).reshape(gx.shape) for c in range(3)], 2).astype(np.uint8)
    rgb = Image.fromarray(rgb).resize((gx.shape[1] * 2, gx.shape[0] * 2), Image.LANCZOS); k = 6 / RC.CELL
    near = np.where((box[:, 0] < gx.max() + 4000) & (box[:, 2] > gx.min() - 4000) & (box[:, 1] < gy.max() + 4000) & (box[:, 3] > gy.min() - 4000))[0]
    out = []
    for move in moves:
        p = rgb.copy(); d = ImageDraw.Draw(p)
        segs = [[(float((x - gx[0, 0]) * k), float((gy[0, 0] - y) * k)) for x, y in lines[i] + move] for i in near]
        for sg in segs: d.line(sg, fill=(255, 255, 255), width=9, joint="curve")
        for sg in segs: d.line(sg, fill=(214, 0, 140), width=4, joint="curve")
        out.append(p)
    w, hh = out[0].size; both = Image.new("RGB", (w * 2 + 24, hh), (255, 255, 255)); both.paste(out[0], (0, 0)); both.paste(out[1], (w + 24, 0))
    H_ = item["target"]["source"]["height"]; qx, qy = np.clip(q[:, 0], 0, full), np.clip(q[:, 1], 0, H_)
    x, y = int(qx.min()), int(qy.min()); BOX[name] = {"sheet": sid, "box": [x, y, int(np.ceil(qx.max())) - x, int(np.ceil(qy.max())) - y]}
    print(name, sid, both.size, BOX[name]["box"]); return both

BOX = {}
C = np.array([514.0, -27.0])
o = json.loads(open(OUT + "fig1-origin-case.json").read())
render(o["name"], (C, np.zeros(2)), 1500, np.zeros(2)).save(OUT + "fig1-panel2.jpg", quality=92)
r = res["Attopeu (E)"]; e = np.array([r["east"], r["north"]], float)
render("Attopeu (E)", (np.zeros(2), e), 2500, e).save(OUT + "fig1-panel3.jpg", quality=92)
json.dump(BOX, open(OUT + "fig1-boxes.json", "w"), indent=1)  # full-scan pixel box each panel shows, for the crop-link citation
