"""2nd-edition Thakhek and Vientiane Ban Keun against their 1st-edition twins, drawn at the twins' published degree-line fits (left.json, confirmed by a look 21 Dec)."""
import json, sys, numpy as np
from pathlib import Path
from PIL import Image
sys.path.insert(0, "scripts/placement")
import degree_lines as D
PX, MARGIN = 32, 25.0
D3 = Path("/private/tmp/claude-501/s/588801336522/scratchpad/dl3"); R = json.loads((D3 / "three.json").read_text())
L = json.loads(Path("work/placement/answers/degree-lines/left.json").read_text())
prep = {}
for name, twin in (("Thakhek 2nd", "Thakhek"), ("Vientiane Ban Keun 2nd", "Vientiane Ban Keun")):
    r = R[name]; t = L[twin]; c = np.array(list(r["corners_km"].values())); win = [c[:,0].min()-MARGIN, c[:,0].max()+MARGIN, c[:,1].min()-MARGIN, c[:,1].max()+MARGIN]
    g, _ = D.picture(t["sheet"]); im = Image.fromarray(g.astype("uint8"))
    A = np.array(t["affine_half_px_to_km"]); Ai = np.linalg.inv(A[:, :2])
    # ground pixel (u,v) -> km (win0+u/PX, win3-v/PX) -> half px = Ai @ (km - A[:,2])
    Mk = np.array([[1/PX, 0, win[0]], [0, -1/PX, win[3]]]); lin = Ai @ Mk[:, :2]; off = Ai @ (Mk[:, 2] - A[:, 2])
    W, H = round((win[1]-win[0])*PX), round((win[3]-win[2])*PX)
    out = im.transform((W, H), Image.AFFINE, (lin[0,0], lin[0,1], off[0], lin[1,0], lin[1,1], off[1]), resample=Image.BILINEAR, fillcolor=128)
    gp = D3 / f"t-{r['sheet'][:8]}-g.jpg"; out.save(gp, quality=90)
    s = Image.open(D3 / f"{r['sheet']}.jpg").convert("L"); sp = D3 / f"m-{r['sheet'][:8]}-s.jpg"; s.save(sp, quality=90)
    full_w = 2.1 * Image.open(D3 / f"{r['sheet'][:8]}.png").width
    F = {"Tha": [(163,276),(3190,277),(3188,3180),(163,3180)], "Vie": [(150,262),(3685,262),(3670,4946),(150,4946)]}[name[:3]]
    prep[name] = {"all": {"q": {"pic_scale": full_w / s.width, "window": win}, "sheets": 1, "s": str(sp), "g": str(gp), "frame": F, "affine_lines": r["affine_half_px_to_km"]}}
    print(name, "ground", W, H, flush=True)
(D3 / "match2-prep.json").write_text(json.dumps(prep, indent=1))
