"""The unlabelled look at the points over 600 m (rule: docs/research/blind-test-cleared.md, "The look").
  export VMA_MAIN=~/Work/Projects/vma-fresh-run/main PYTHONPATH=work/placement:work/placement/score:scripts/indochine100k:scripts/placement:docs/paper-placement/journal
  python3 scripts/indochine100k/blind_cleared_look.py build | serve (http://127.0.0.1:8843) | score (once)
Four pictures an item: the old map, then the sheet's place, the click and a decoy in random order. Rivers are drawn on the old map when each of the three views holds at least 4 km of them; else relief."""
import json, random, sys
CMD = sys.argv[1]; sys.argv = ["x", "none"]
from http.server import BaseHTTPRequestHandler, HTTPServer
import numpy as np
import ground as Q
from PIL import Image, ImageDraw
N, B, RT, RC, ndi = Q.N, Q.B, Q.RT, Q.RC, Q.ndi
W = N.REPO / "work/indochine-100k/blind-cleared"; PICS = W / "look"; KEY, ANS = W / "look-key.json", W / "look-answers.json"
PX, HALF, SIDE = 12.0, 4000, 667; MIN_KM = 4.0

def items():
    rng = random.Random("cleared1:look"); S = json.loads((W / "score.json").read_text()); P = json.loads((W / "points.json").read_text())["sheets"]; far = []
    for r in S["rows"]:
        if r["miss"] > 600:
            ann = Q.ann_of(r["sheet"])
            for i, p in enumerate(P[r["sheet"]]["pairs"]):
                e = RT.bonne(B.warp(ann)(np.array([p["pixel"]], float)))[0] - RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]
                if np.hypot(*e) > 600: far.append(dict(kind="far", sheet=r["sheet"], name=r["name"], point=i, pixel=p["pixel"], click=e.tolist()))
    good = [r for r in Q.rows_() if r["sheet"] not in Q.BAD and np.hypot(*r["click"]) < 150]; con = []
    for r in rng.sample(good, len(far)):
        d, a = float(np.hypot(*rng.choice(far)["click"])), rng.uniform(0, 2 * np.pi); con.append(dict(kind="control", sheet=r["sheet"], name=r["name"], pixel=r["pixel"], click=[d * np.cos(a), d * np.sin(a)]))
    out = far + con; rng.shuffle(out)
    for x in out:
        d, a = np.hypot(*x["click"]), np.arctan2(x["click"][1], x["click"][0]) + rng.uniform(np.pi / 3, 5 * np.pi / 3); x["decoy"] = [float(d * np.cos(a)), float(d * np.sin(a))]; x["order"] = rng.sample(["sheet", "click", "decoy"], 3)
    return out

def build():
    assert not KEY.exists(), "built once"; PICS.mkdir(exist_ok=True); _, lines, box, pics = Q.RS.load(); its = items()
    for n, x in enumerate(its, 1):
        ann = Q.ann_of(x["sheet"]); warp = B.warp(ann); im = Image.open(pics[x["sheet"]]).convert("RGB"); k = im.width / ann["items"][0]["target"]["source"]["width"]; a = np.asarray(im); p = np.array(x["pixel"], float)
        t = np.linspace(-1300, 1300, 11); u, v = np.meshgrid(t, t); q = p + np.stack([u.ravel(), v.ravel()], 1); ll = warp(q); g = RT.bonne(ll); o = RT.bonne(warp(p[None]))[0]
        lin = lambda z: np.c_[z / 1e4, np.ones(len(z))]; quad = lambda z: np.c_[z / 1e4, (z / 1e4) ** 2, z[:, :1] * z[:, 1:] / 1e8, np.ones(len(z))]
        back = np.linalg.lstsq(lin(g - o), q, rcond=None)[0]; geo = np.linalg.lstsq(quad(g - o), ll, rcond=None)[0]; s = -HALF + PX * np.arange(SIDE); X, Y = np.meshgrid(s, -s); w = lin(np.c_[X.ravel(), Y.ravel()]) @ back * k
        old = Image.fromarray(np.stack([ndi.map_coordinates(a[..., c], [w[:, 1], w[:, 0]], order=1, mode="constant", cval=255).reshape(SIDE, SIDE) for c in range(3)], 2).astype(np.uint8))
        def rivers(move):
            c = o - np.array(move); lo, hi = c - HALF, c + HALF; return [lines[m] - c for m in np.where((box[:, 0] < hi[0]) & (box[:, 2] > lo[0]) & (box[:, 1] < hi[1]) & (box[:, 3] > lo[1]))[0]]
        def km(R): return sum(np.hypot(*np.diff(l, axis=0).T)[(abs(l[:-1]) < HALF).all(1)].sum() for l in R) / 1000
        move = dict(sheet=[0., 0.], click=x["click"], decoy=x["decoy"]); R = {m: rivers(v) for m, v in move.items()}; x["by"] = "rivers" if min(map(km, R.values())) >= MIN_KM else "relief"
        def ring(i): d = ImageDraw.Draw(i); c = SIDE / 2; d.ellipse([c - 14, c - 14, c + 14, c + 14], outline=(0, 0, 0), width=3); return i
        def view(m):
            if x["by"] == "rivers": i, col = old.copy(), (225, 0, 0)
            else:
                z = np.c_[X.ravel(), Y.ravel()] - np.array(move[m]); l = quad(z) @ geo
                with Q.rasterio.open(RC.MAIN / "dem-glo30/all.vrt") as f:
                    ww = Q.from_bounds(l[:, 0].min() - .01, l[:, 1].min() - .01, l[:, 0].max() + .01, l[:, 1].max() + .01, f.transform).round_offsets().round_lengths(); e = f.read(1, window=ww, boundless=True, fill_value=0).astype(np.float32); T = f.window_transform(ww)
                z = ndi.gaussian_filter(ndi.map_coordinates(e, [(l[:, 1] - T.f) / T.e - .5, (l[:, 0] - T.c) / T.a - .5], order=1, mode="nearest").reshape(SIDE, SIDE), 1.5); gy, gx = np.gradient(z, PX)
                rgb = np.stack([150 + 100 * np.clip((.7 + .7 * (gx - gy)) / np.sqrt(1 + 4 * (gx ** 2 + gy ** 2)), 0, 1)] * 3, 2)
                for st, col in ((25, (190, 140, 90)), (100, (120, 60, 20))): b = np.floor(z / st); rgb[(b != np.roll(b, 1, 0)) | (b != np.roll(b, 1, 1))] = col
                i, col = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)), (0, 80, 220); d = ImageDraw.Draw(i); f = np.hypot(*np.mgrid[-37:38, -37:38]) <= 37
                for r_, c_ in zip(*np.where((z == ndi.maximum_filter(z, footprint=f)))): 
                    if 10 < r_ < SIDE - 10 and 10 < c_ < SIDE - 40: d.polygon([(c_, r_ - 6), (c_ - 5, r_ + 4), (c_ + 5, r_ + 4)], fill="red"); d.text((c_ + 7, r_ - 8), f"{z[r_, c_]:.0f}", fill="red", font=Q.small)
            d = ImageDraw.Draw(i)
            for l in R[m]: d.line([(float((h + HALF) / PX), float((HALF - v) / PX)) for h, v in l], fill=col, width=2)
            return ring(i)
        ring(old.copy()).save(PICS / f"{n}-0.jpg", quality=90)
        for j, m in enumerate(x["order"], 1): view(m).save(PICS / f"{n}-{j}.jpg", quality=90)
    KEY.write_text(json.dumps(its, indent=1, ensure_ascii=False)); print("items", len(its), "by rivers", sum(x["by"] == "rivers" for x in its))

PAGE = """<!doctype html><meta charset=utf-8><title>Which one fits?</title><style>body{font:18px system-ui;margin:14px;background:#fff;color:#111}#g{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}img{width:100%;display:block}b{font-size:22px}</style>
<p id=h></p><div id=g></div><script>
let n=0,T=0;const h=document.getElementById('h'),g=document.getElementById('g');
async function next(){const s=await(await fetch('/state')).json();n=s.next;T=s.total;if(!n){g.innerHTML='';h.innerHTML='<b>Done.</b> Tell Claude. (Z: undo the last)';return}
h.innerHTML=`<b>${n} of ${T}</b> &nbsp; Which picture fits the old map? Rivers: red should lie on the old blue. Relief: hills and heights should match. Keys <b>1 2 3</b>, <b>0</b> none or cannot tell, <b>Z</b> undo.`;
g.innerHTML=[0,1,2,3].map(j=>`<div><b>${j||'old map'}</b><img src="/${n}-${j}.jpg"></div>`).join('')}
onkeydown=async e=>{const k=e.key.toLowerCase();if(!'0123z'.includes(k)||k.length!=1||e.repeat||(!n&&k!='z'))return;await fetch('/answer',{method:'POST',body:JSON.stringify({item:n,key:k})});next()};next()</script>"""

def serve():
    T = len(json.loads(KEY.read_text())); load = lambda: json.loads(ANS.read_text()) if ANS.exists() else []
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def out(self, b, t="application/json"): self.send_response(200); self.send_header("Content-Type", t); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            if self.path == "/": return self.out(PAGE.encode(), "text/html")
            if self.path == "/state": a = len(load()); return self.out(json.dumps(dict(next=a + 1 if a < T else 0, total=T)).encode())
            f = PICS / self.path.strip("/").split("/")[-1]
            return self.out(f.read_bytes(), "image/jpeg") if f.suffix == ".jpg" and f.exists() else self.send_error(404)
        def do_POST(self):
            x = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); a = load()
            if x["key"] == "z": a = a[:-1]
            elif x["item"] == len(a) + 1 and x["key"] in "0123": a.append(int(x["key"]))
            ANS.write_text(json.dumps(a)); self.out(b"{}")
    print("http://127.0.0.1:8843/", flush=True); HTTPServer(("127.0.0.1", 8843), H).serve_forever()

def score():
    out = W / "look-score.json"; assert not out.exists(), "scored once"; K, a = json.loads(KEY.read_text()), json.loads(ANS.read_text()); assert len(a) == len(K), "not finished"
    for x, y in zip(K, a): x["picked"] = x["order"][y - 1] if y else "none"
    c = [x["picked"] == "sheet" for x in K if x["kind"] == "control"]; used = np.mean(c) >= .9; S = json.loads((W / "score.json").read_text()); off = []
    gone = {(x["sheet"], x["point"]) for x in K if x["kind"] == "far" and x["picked"] == "sheet"} if used else set()
    for r in S["rows"]:
        if r["miss"] > 600: m = sum(e > 600 and (r["sheet"], i) not in gone for i, e in enumerate(r["each"])); off += [r["name"]] if m >= len(r["each"]) / 2 else []
    j = dict(controls=[int(sum(c)), len(c)], look_used=bool(used), far=[(x["name"], round(float(np.hypot(*x["click"]))), x["by"], x["picked"]) for x in K if x["kind"] == "far"], off=off, scored=len(S["rows"]), verdict="pass" if not off else "unclear" if len(off) <= 2 else "fail")
    out.write_text(json.dumps(j, indent=1, ensure_ascii=False)); print(json.dumps(j, indent=1, ensure_ascii=False))

if __name__ == "__main__": {"build": build, "serve": serve, "score": score}[CMD]()
