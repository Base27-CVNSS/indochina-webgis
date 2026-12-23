"""Yes/no page for the doubtful clicks still open (rule: docs/research/fit-look.md).
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/fit_look.py draw | serve | score
Page: http://127.0.0.1:8838 . Run from the vma-indochine root. Local data only."""
import json, random, re, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np

import river_check as RC, river_sweep as RS
import click_referee as CR
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

M, B, RT = RC.M, RC.B, RC.RT
W = M.ROOT / "fit-look"; PORT = 8838; size = CR.size
KM, STEP = 8000, 8.0                                         # square, metres; metres per picture pixel

def spots():
    ref = json.loads((RC.W / "referee.json").read_text())["rows"]; wide = json.loads((RC.W / "wide.json").read_text())["rows"]
    doubt = {(r["sheet"], *r["click"]) for r in wide if size(r["click"]) > 600 and r["river_6km"] and size(r["river_6km"]) <= 300}
    L, _, _, pics = RS.load(); old = json.loads((RC.W / "windows-all.json").read_text())
    for r in ref:                                            # 1st edition: the window the click falls in, 2 km search
        if r["ed"] == "1st" and size(r["click"]) > 600:
            ann = L["1st"]["ann"][r["sheet"]]; blue, _, (x0, y1) = RC.on_ground(ann, pics[r["sheet"]]); ny, nx = blue.shape
            o = RT.bonne(B.warp(ann)(np.array([pixel(r)], float)))[0]
            j = min(2, max(0, int((o[0] - x0) / RC.CELL * 3 / nx))); i = min(2, max(0, int((y1 - o[1]) / RC.CELL * 3 / ny))); w = old[r["sheet"]][3 * i + j]
            if w and size(w) <= 300: doubt.add((r["sheet"], *r["click"]))
    op = [r for r in ref if (r["sheet"], *r["click"]) in doubt and CR.verdict(r, r["click"]) is None]
    used = {r["sheet"] for r in op}; rng = random.Random("fit-look")
    def pick(ok):
        x = [r for r in ref if CR.verdict(r, r["click"]) == "right" and ok(r) and r["sheet"] not in used]; rng.shuffle(x); got = []
        for r in x:
            if r["sheet"] not in used and len(got) < 9: got.append(r); used.add(r["sheet"])
        return got
    near = pick(lambda r: size(r["click"]) <= 300 and size(CR.answer(r)) <= 300); off = pick(lambda r: size(r["click"]) > 600 and size(CR.answer(r)) > 600)
    return [dict(r, kind=k, pixel=pixel(r)) for k, x in (("open", op), ("in place", near), ("off", off)) for r in x], L, pics, rng

PTS = {}
def pixel(r):
    if not PTS:
        for f in CR.FOLDERS:
            for sid, v in json.loads((M.ROOT / f / "points.json").read_text())["sheets"].items(): PTS.setdefault(sid, []).extend(v["pairs"])
    ann = LIVE[r["ed"]]["ann"][r["sheet"]]
    for p in PTS[r["sheet"]]:
        v = RT.bonne(B.warp(ann)(np.array([p["pixel"]], float)))[0] - RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]
        if [round(float(x)) for x in v] == r["click"]: return p["pixel"]
    raise LookupError(r["name"])

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    S, L, pics, rng = spots(); _, lines, box, _ = RS.load(); W.mkdir(exist_ok=True); (W / "pictures").mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!answers.json\n!score.json\n!.gitignore\n")
    rng.shuffle(S); n = int(KM / STEP)
    for i, r in enumerate(S):
        ann = L[r["ed"]]["ann"][r["sheet"]]; item = ann["items"][0]; warp = B.warp(ann); full = item["target"]["source"]["width"]
        poly = np.array([p.split(",") for p in re.search(r'points="([^"]+)"', item["target"]["selector"]["value"]).group(1).split()], float); lo, hi = poly.min(0), poly.max(0)
        u, v = np.meshgrid(np.linspace(lo[0], hi[0], 12), np.linspace(lo[1], hi[1], 12)); px = np.stack([u.ravel(), v.ravel()], 1); xy = RT.bonne(warp(px)); mid, sc = xy.mean(0), 2e4
        back = np.linalg.lstsq(RC.terms((xy - mid) / sc), px, rcond=None)[0]; c = RT.bonne(warp(np.array([r["pixel"]], float)))[0]
        ring = RT.bonne(warp(poly)); c = np.clip(c, ring.min(0) + KM / 2, ring.max(0) - KM / 2)          # keep the square on the sheet
        x0, y1 = c[0] - KM / 2, c[1] + KM / 2; gx, gy = np.meshgrid(x0 + STEP * np.arange(n), y1 - STEP * np.arange(n))
        im = Image.open(pics[r["sheet"]]).convert("RGB"); k = im.width / full; a = np.asarray(im); q = RC.terms((np.stack([gx.ravel(), gy.ravel()], 1) - mid) / sc) @ back
        rgb = Image.fromarray(np.stack([ndi.map_coordinates(a[..., b], [q[:, 1] * k, q[:, 0] * k], order=1, mode="constant", cval=255).reshape(n, n) for b in range(3)], 2).astype(np.uint8))
        d = ImageDraw.Draw(rgb)
        def bar():
            d.rectangle([14, n - 44, 34 + 600 / STEP, n - 12], fill="white"); d.line([24, n - 20, 24 + 600 / STEP, n - 20], fill="black", width=5); d.text((36, n - 40), "600 m", fill="black")
        bar(); rgb.save(W / "pictures" / f"{i}-plain.jpg", quality=88); hit = 0
        for j in np.where((box[:, 0] < x0 + KM) & (box[:, 2] > x0) & (box[:, 1] < y1) & (box[:, 3] > y1 - KM))[0]:
            hit += 1; d.line([(float((x - x0) / STEP), float((y1 - y) / STEP)) for x, y in lines[j]], fill=(225, 0, 0), width=3)
        bar(); rgb.save(W / "pictures" / f"{i}-rivers.jpg", quality=88); r["red_lines"] = hit
    order = list(range(len(S))); rep = rng.sample(order[:20], 4); order += rep
    out.write_text(json.dumps(dict(spots=S, order=order), indent=1, ensure_ascii=False))
    print({k: [(r["name"], r["red_lines"]) for r in S if r["kind"] == k] for k in ("open", "in place", "off")})

PAGE = """<!doctype html><meta charset=utf-8><title>Does it fit?</title><style>
body{margin:0;font:16px system-ui;background:#f4f1ea;color:#222;text-align:center}h1{font-size:20px;margin:12px 0 2px}p{margin:2px 0 8px}
img{height:calc(100vh - 170px);max-width:96vw;object-fit:contain;border:1px solid #999}button{font:inherit;padding:10px 18px;margin:8px 6px;border:1px solid #555;background:#fff;cursor:pointer}</style>
<h1>Do the red lines follow the sheet's rivers?</h1><p><span id=n></span> Red = rivers today. Black bar = 600 m. Hold <b>Space</b> to hide the red.</p>
<div id=m><img id=i><br><button onclick="say('off')">&larr; Doesn't fit</button><button onclick="say('unsure')">&darr; Can't tell</button><button onclick="say('fits')">&rarr; Fits</button><button onclick="say('undo')">Z Undo</button></div>
<script>let s,busy=0,t;async function go(u,o){s=await(await fetch(u,o)).json();n.textContent=s.done+' of '+s.total+'.';if(s.spot===null)m.innerHTML='<h1>All done. Thank you.</h1>';else{i.src='/p/'+s.spot+'-rivers.jpg';new Image().src='/p/'+s.spot+'-plain.jpg'}t=Date.now();busy=0}
function say(a){if(busy||(s.spot===null&&a!='undo'))return;busy=1;go('/say',{method:'POST',body:JSON.stringify({a,at:s.done,ms:Date.now()-t})})}
onkeydown=e=>{if(e.repeat)return;let k={ArrowLeft:'off',ArrowRight:'fits',ArrowDown:'unsure',z:'undo',Z:'undo'}[e.key];if(k){e.preventDefault();say(k)}if(e.key==' '&&s.spot!==null){e.preventDefault();i.src='/p/'+s.spot+'-plain.jpg'}}
onkeyup=e=>{if(e.key==' '&&s.spot!==null)i.src='/p/'+s.spot+'-rivers.jpg'};go('/next')</script>"""

def serve():
    order = json.loads((W / "draw.json").read_text())["order"]; f = W / "answers.json"; A = json.loads(f.read_text()) if f.exists() else []
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def out(self, b, t): self.send_response(200); self.send_header("Content-Type", t); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
        def state(self): self.out(json.dumps(dict(done=len(A), total=len(order), spot=order[len(A)] if len(A) < len(order) else None)).encode(), "application/json")
        def do_GET(self):
            p = re.fullmatch(r"/p/(\d+-(?:plain|rivers)\.jpg)", self.path)
            if p: self.out((W / "pictures" / p[1]).read_bytes(), "image/jpeg")
            elif self.path == "/next": self.state()
            elif self.path == "/": self.out(PAGE.encode(), "text/html; charset=utf-8")
            else: self.send_error(404)
        def do_POST(self):
            j = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if j["a"] == "undo": A and A.pop()
            elif j["a"] in ("fits", "off", "unsure") and j["at"] == len(A) < len(order): A.append(dict(spot=order[len(A)], a=j["a"], ms=j["ms"], t=time.strftime("%FT%T")))
            f.write_text(json.dumps(A, indent=1)); self.state()
    print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    D = json.loads((W / "draw.json").read_text()); A = json.loads((W / "answers.json").read_text()); S = D["spots"]; assert len(A) == len(D["order"]), "not finished"
    first = {a["spot"]: a["a"] for a in reversed(A)}; n = len(S); known = [(r, first[i]) for i, r in enumerate(S) if r["kind"] != "open"]; said = [(r, a) for r, a in known if a != "unsure"]
    wrong = [r["name"] for r, a in said if (a == "fits") != (r["kind"] == "in place")]; flips = sum({first[a["spot"]], a["a"]} == {"fits", "off"} for a in A[n:])
    j = dict(known_answered=len(said), known_wrong=wrong, flips=flips, holds=len(said) >= 12 and len(wrong) <= 1 and flips <= 1, open=[dict(ed=r["ed"], name=r["name"], click_m=round(size(r["click"])), said=first[i]) for i, r in enumerate(S) if r["kind"] == "open"], minutes=round(sum(min(a["ms"], 120000) for a in A) / 6e4, 1))
    out.write_text(json.dumps(j, indent=1, ensure_ascii=False)); print(json.dumps(j, indent=1, ensure_ascii=False))

LIVE = json.loads((M.ROOT / "live-compare/live.json").read_text())
if __name__ == "__main__": {"draw": draw, "serve": serve, "score": score}[sys.argv[1]]()
