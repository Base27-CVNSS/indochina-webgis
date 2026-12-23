"""The two weak ones (Thakhek, Vientiane Ban Keun, 2nd ed.) against the content of placed sheets around them: auto_match.fit with the frozen settings and scale check of its second test.
Ground built twice: all placed sheets, and without the 1st-edition sheet of the same name (itself placed by its degree lines)."""
import json, sys, numpy as np
from pathlib import Path
from PIL import Image
sys.path.insert(0, "scripts/placement")
import auto_match as M, by_hand as B, look_pair as P
P.PX = M.PX; B.cut.tools()
D3 = Path("/private/tmp/claude-501/s/588801336522/scratchpad/dl3"); R = json.loads((D3 / "three.json").read_text())
placed, ed = {}, {}
for e in ("1st", "2nd"):
    for i in B.modules.sheets(B.modules.edition(e), None):
        ed[i] = e
        try: v = B.verdict(e, i)
        except FileNotFoundError: continue
        if not v["declined"]: placed[i] = B.frame_of(v)
TWIN = {"Thakhek 2nd": "Thakhek", "Vientiane Ban Keun 2nd": "Vientiane Ban Keun"}
def ground(win, skip):
    W, H = round((win[1]-win[0])*M.PX), round((win[3]-win[2])*M.PX); out = Image.new("RGB", (W, H), (128,128,128)); used = []
    for j, f in placed.items():
        if j in skip or f[1] < win[0] or f[0] > win[1] or f[3] < win[2] or f[2] > win[3] or P.source(ed[j], j)[3]: continue
        im, mask = P.on_grid(ed[j], j, f, win); out.paste(im, (0,0), mask); used.append(B.NAME.get(j, j[:8]))
    return out, used
out = {}
for name in TWIN:
    r = R[name]; i = r["sheet"]; c = np.array(list(r["corners_km"].values())); win = [c[:,0].min()-M.MARGIN, c[:,0].max()+M.MARGIN, c[:,1].min()-M.MARGIN, c[:,1].max()+M.MARGIN]
    s = Image.open(D3 / f"{i}.jpg").convert("L"); w = round(s.width); s.save(D3 / f"m-{i[:8]}-s.jpg", quality=90)
    full_w = 2.1 * Image.open(D3 / f"{i[:8]}.png").width; q = {"pic_scale": full_w / s.width, "window": win}
    twin = {j for j in placed if B.NAME.get(j) == TWIN[name]}
    res = {}
    for label, skip in (("all", {i}), ("without twin", {i} | twin)):
        g, used = ground(win, skip); g.convert("L").save(D3 / f"m-{i[:8]}-g-{label[:3]}.jpg", quality=90)
        res[label] = {"q": q, "sheets": len(used), "s": str(D3 / f"m-{i[:8]}-s.jpg"), "g": str(D3 / f"m-{i[:8]}-g-{label[:3]}.jpg"), "frame": {"Tha": [(163,276),(3190,277),(3188,3180),(163,3180)], "Vie": [(150,262),(3685,262),(3670,4946),(150,4946)]}[name[:3]], "affine_lines": r["affine_half_px_to_km"]}
        print(name, label, len(used), 'sheets', flush=True)
    out[name] = res
(D3 / "match2-prep.json").write_text(json.dumps(out, indent=1))
