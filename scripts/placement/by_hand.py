"""The 20 sheets left, placed by matching points (rule: docs/research/by-hand-20.md). Saved tiles only.

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/placement TRAIN_PYTHON scripts/placement/by_hand.py draw | page | score"""

import json, os, random, subprocess, sys, tempfile, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from pyproj import Transformer
import look_place as L
import look_pair as P
from vma_place import cut, modules, store
from vma_place.paths import REPO
from vma_place.shape import ORIGIN, SHIFT, ellipsoid, projection

RUNS = REPO / "work/placement/runs"; A = REPO / "work/placement/answers/by-hand-20"; KEY, ANS, PICS = A / "key.json", A / "answers.json", A / "pictures"
store.ROOT, store.UNDER = RUNS / "modules-2026-12-21-a/helped", RUNS / "modules-2026-12-21-a/results"
DECIDED = RUNS / "modules-2026-12-21-b/results"; PX, MARGIN, PORT = 25, 25.0, 8852; P.PX = PX
rd = lambda p: json.loads(Path(p).read_text()); NAME = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]
FWD = Transformer.from_crs(ellipsoid(), projection(False), always_xy=True); INV = Transformer.from_crs(projection(False), ellipsoid(), always_xy=True)
km_of = lambda lon, lat: (lambda x, y: ((x - SHIFT[0]) / 1000, (y - SHIFT[1]) / 1000))(*FWD.transform(lon, lat))
lonlat_of = lambda x, y: INV.transform(x * 1000 + SHIFT[0], y * 1000 + SHIFT[1])
LEFT20 = "0bde07b3 130371ca 17a0da3d 3f82b037 43b6937f 46410e03 49717028 56264af3 5a9491f7 6408a404 79ec6c29 840d85cc 9b425ee7 a2104ba5 a5e4cf58 287d7a08 3b2b62bb a43b9aba c4963daf".split() + ["Vientiane Ban Keun"]


def verdict(ed, i): return rd(DECIDED / ed / "verdict" / f"{i}.json")


def frame_of(v):
    a = v["answer"] or {}; f = a.get("frame") or a.get("nearest")
    return f.get("frame") if isinstance(f, dict) else f


def scan(ed, i):
    w, h = store.load(ed, "cut", i)["answer"]["scan"]; return w, h, round(w / 2.1)


def area(ed, i, cells, titles):
    if c := cells[ed].get(i): return list(c), "catalogue"
    if f := frame_of(verdict(ed, i)): return f, "the run's claim"
    x, y = np.mean(titles[i], 0); return [x - 18.75, x + 18.75, y - 25, y + 25], "the title's places"


def ground(win):
    """Today's relief and rivers on the survey's km grid."""
    W, H = round((win[1] - win[0]) * PX), round((win[3] - win[2]) * PX); te = [win[0] * 1000 + SHIFT[0], win[2] * 1000 + SHIFT[1], win[1] * 1000 + SHIFT[0], win[3] * 1000 + SHIFT[1]]
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["gdalwarp", "-q", "-s_srs", ellipsoid(), "-t_srs", projection(False), "-te", *map(str, te), "-ts", str(W), str(H), "-r", "bilinear", "-ot", "Float32", str(L.DEM), f"{t}/d.tif"], check=True)
        z = np.asarray(Image.open(f"{t}/d.tif"), float)
    gy, gx = np.gradient(z, 1000 / PX); s = np.clip(.75 + (gx - gy) * 1.6, .25, 1); rgb = np.stack([s * 240, s * 235, s * 215], 2); rgb[z <= .01] = (150, 190, 225)
    im = Image.fromarray(rgb.astype(np.uint8)); d = ImageDraw.Draw(im)
    for line in L.rivers([win]):
        pts = [km_of(lon, lat) for lon, lat, *_ in line]; d.line([((x - win[0]) * PX, (win[3] - y) * PX) for x, y in pts], fill=(40, 90, 190), width=3)
    return im


def draw():
    assert not KEY.exists(), "the draw is made once"
    cut.tools(); rng = random.Random(20261233); ed, placed = {}, {}
    cells = {e: rd(REPO / f"work/placement/inputs/catalogue-cells-{e}.json")["cells"] for e in ("1st", "2nd")}; titles = rd(REPO / "work/placement/inputs/title-places.json")["places"]
    for e in ("1st", "2nd"):
        for i in modules.sheets(modules.edition(e), None):
            ed[i] = e; v = verdict(e, i)
            if not v["declined"]: placed[i] = frame_of(v)
    ask = [next(i for i in ed if i.startswith(p) or NAME.get(i) == p) for p in LEFT20]
    used = {q["sheet"] for f in ("looks-2026-12-21/key.json", "looks-2026-12-21-b/key.json", "left-25-look/key.json") for q in rd(REPO / "work/placement/answers" / f)}
    saved = lambda e, i: not sum(not p.exists() for _, p in cut.tile_files(i, [0, 0, *scan(e, i)[:2]], scan(e, i)[2]))
    pool = sorted(i for i, f in placed.items() if ed[i] == "1st" and i not in used and cells["1st"].get(i) == f and store.load("1st", "type", i)["answer"]["type"] == "double"); rng.shuffle(pool)
    controls = [i for i in pool if saved("1st", i)][:2]; Q = [{"sheet": i, "edition": ed[i], "control": False} for i in ask] + [{"sheet": i, "edition": "1st", "control": True} for i in controls]
    rng.shuffle(Q); PICS.mkdir(parents=True); sizes = []
    for n, q in enumerate(Q):
        i, e = q["sheet"], q["edition"]; a, how = area(e, i, cells, titles); win = [a[0] - MARGIN, a[1] + MARGIN, a[2] - MARGIN, a[3] + MARGIN]
        w, h, lw = scan(e, i); assert saved(e, i), i
        left = cut.picture(i, cut.cut(i, {"m": ([0, 0, w, h], lw)})["m"]).convert("RGB")
        right = ground(win)
        for j, f in placed.items():
            if j == i or f[1] < win[0] or f[0] > win[1] or f[3] < win[2] or f[2] > win[3] or P.source(ed[j], j)[3]: continue
            im, mask = P.on_grid(ed[j], j, f, win); right.paste(im, (0, 0), mask)
        left.save(PICS / f"{n}-0.jpg", quality=85); right.save(PICS / f"{n}-1.jpg", quality=85); sizes.append([left.size, right.size])
        q.update(n=n, name=NAME[i], window=win, area_from=how, scan=[w, h], left_width=lw); print(n, NAME[i], how, "control" if q["control"] else "", flush=True)
    KEY.write_text(json.dumps(Q, indent=1, ensure_ascii=False)); (A / "draw.json").write_text(json.dumps({"sizes": sizes})); print(len(Q), "sheets")


PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Matching points</title><style>
*{box-sizing:border-box}body{font:15px system-ui;margin:0;background:#f4f4f0;color:#111;height:100vh;display:flex;flex-direction:column;overflow:hidden}
header,footer{padding:6px 12px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}main{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:0 6px}
.p{position:relative;overflow:hidden;background:#777;cursor:crosshair;touch-action:none}.w{position:absolute;left:0;top:0;transform-origin:0 0}.w img{display:block;max-width:none;user-select:none;-webkit-user-drag:none}
.m{position:absolute;border:2px solid #e00;border-radius:50%;transform:translate(-50%,-50%);pointer-events:none;color:#e00;font:bold 12px system-ui;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.35)}
.m.pend{border-color:#f80;color:#f80}kbd{font:13px ui-monospace,monospace;background:#ddd;padding:1px 6px;border-radius:3px}#msg{color:#a00}b#n{font-size:18px}</style></head><body>
<header><b id="pos"></b><b id="n"></b><span>Click a point on the <b>sheet</b> (left), then <b>the same point</b> on the right: a village, river mouth, crossroads, peak. At least 6 pairs, spread over the sheet. Old sheets on the right are better than today's relief.</span><span id="msg" role="status"></span></header>
<main><div class="p" id="L"><div class="w"><img alt="the sheet"></div></div><div class="p" id="R"><div class="w"><img alt="the ground where it should lie"></div></div></main>
<footer><span><kbd>Enter</kbd> done with this sheet</span><span><kbd>u</kbd> can't place it</span><span><kbd>Backspace</kbd> undo</span><span><kbd>←</kbd><kbd>→</kbd> sheets</span><span>Scroll to zoom, drag to move (each side on its own).</span></footer>
<script>
let S=[],Z=[],k=0,t0=0,pend=null;const $=i=>document.getElementById(i);const V={L:{s:1,x:0,y:0},R:{s:1,x:0,y:0}};
const pane=id=>$(id),wrap=id=>$(id).querySelector('.w'),img=id=>$(id).querySelector('img');
function put(id){const v=V[id];wrap(id).style.transform=`translate(${v.x}px,${v.y}px) scale(${v.s})`;wrap(id).querySelectorAll('.m').forEach(m=>{const r=22/v.s;m.style.width=m.style.height=r+'px';m.style.fontSize=(11/v.s)+'px';m.style.borderWidth=(2/v.s)+'px'})}
function fit(id,sz){const r=pane(id).getBoundingClientRect(),v=V[id];v.s=Math.min(r.width/sz[0],r.height/sz[1]);v.x=(r.width-sz[0]*v.s)/2;v.y=(r.height-sz[1]*v.s)/2;put(id)}
function marks(){for(const id of ['L','R']){wrap(id).querySelectorAll('.m').forEach(m=>m.remove())}
const add=(id,x,y,t,c)=>{const m=document.createElement('div');m.className='m'+(c?' pend':'');m.style.left=x+'px';m.style.top=y+'px';m.textContent=t;wrap(id).appendChild(m)};
S[k].pairs.forEach((p,j)=>{add('L',p[0],p[1],j+1);add('R',p[2],p[3],j+1)});if(pend)add('L',pend[0],pend[1],S[k].pairs.length+1,1);put('L');put('R');
$('n').textContent=S[k].pairs.length+' pairs'+(pend?' + 1 waiting for its match':'')}
function show(){pend=null;$('pos').textContent=(k+1)+' / '+S.length;['L','R'].forEach((id,m)=>{const i=img(id);i.width=Z[k][m][0];i.height=Z[k][m][1];i.src='/img/'+k+'-'+m;fit(id,Z[k][m])});marks();
$('msg').textContent=S.every(o=>o.status)?'All done. Tell Claude you are done.':S[k].status?'saved: '+(S[k].status=='done'?'done':"can't place"):'';t0=performance.now()}
for(const id of ['L','R']){const p=pane(id);let drag=null,moved=0;
p.onwheel=e=>{e.preventDefault();const r=p.getBoundingClientRect(),v=V[id],cx=e.clientX-r.left,cy=e.clientY-r.top,n=Math.min(8,Math.max(.02,v.s*Math.exp(-e.deltaY*(e.ctrlKey?.01:.002))));v.x=cx-(cx-v.x)*n/v.s;v.y=cy-(cy-v.y)*n/v.s;v.s=n;put(id)};
p.onpointerdown=e=>{p.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,V[id].x,V[id].y];moved=0};
p.onpointermove=e=>{if(!drag)return;const dx=e.clientX-drag[0],dy=e.clientY-drag[1];moved=Math.max(moved,Math.abs(dx)+Math.abs(dy));if(moved>4){V[id].x=drag[2]+dx;V[id].y=drag[3]+dy;put(id)}};
p.onpointerup=e=>{if(drag&&moved<=4){const r=p.getBoundingClientRect(),v=V[id],x=(e.clientX-r.left-v.x)/v.s,y=(e.clientY-r.top-v.y)/v.s;
if(id=='L'){pend=[x,y]}else if(pend){S[k].pairs.push([pend[0],pend[1],x,y]);pend=null}else{$('msg').textContent='Click the sheet (left) first.'}marks()}drag=null}}
async function save(status){if(status=='done'&&S[k].pairs.length<6){$('msg').textContent='At least 6 pairs, or u if it cannot be placed.';return}
const r=await fetch('/answer',{method:'POST',body:JSON.stringify({n:k,status,pairs:S[k].pairs,secs:(performance.now()-t0)/1000})});if(!r.ok){$('msg').textContent='Not saved. Press again.';return}
S[k].status=status;if(k<S.length-1)k++;show()}
document.addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.repeat)return;if(e.key=='Enter')save('done');else if(e.key=='u')save('cannot');
else if(e.key=='Backspace'){e.preventDefault();if(pend)pend=null;else S[k].pairs.pop();marks()}else if(e.key=='ArrowLeft'&&k>0){k--;show()}else if(e.key=='ArrowRight'&&k<S.length-1){k++;show()}});
addEventListener('resize',()=>S.length&&show());
Promise.all(['/state','/sizes'].map(u=>fetch(u).then(r=>r.json()))).then(([a,z])=>{S=a;Z=z;k=Math.max(0,S.findIndex(o=>!o.status));show()});
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, code, body, ctype="application/json"):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        a = rd(ANS) if ANS.exists() else {}; n = len(rd(KEY))
        if self.path == "/": return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state": return self.send(200, json.dumps([{"status": (a.get(str(j)) or {}).get("status"), "pairs": (a.get(str(j)) or {}).get("pairs", [])} for j in range(n)]).encode())
        if self.path == "/sizes": return self.send(200, json.dumps(rd(A / "draw.json")["sizes"]).encode())
        if self.path.startswith("/img/"):
            name = self.path[5:]; f = PICS / f"{name}.jpg"
            if f.parent == PICS and f.exists(): return self.send(200, f.read_bytes(), "image/jpeg")
        self.send(404, b"")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); n = int(b["n"])
        if b["status"] not in ("done", "cannot") or n not in range(len(rd(KEY))): return self.send(400, b"")
        a = rd(ANS) if ANS.exists() else {}
        a[str(n)] = {"status": b["status"], "pairs": [[float(v) for v in p[:4]] for p in b["pairs"]], "secs": round(float(b["secs"]), 1), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        t = ANS.with_suffix(".tmp"); t.write_text(json.dumps(a, indent=1)); os.replace(t, ANS); self.send(200, b"{}")


def fit_pairs(q, pairs):
    """(pixel -> km affine, scan points, km points)"""
    s = q["scan"][0] / q["left_width"]; win = q["window"]
    px = np.array([[p[0] * s, p[1] * s] for p in pairs]); kmp = np.array([[win[0] + p[2] / PX, win[3] - p[3] / PX] for p in pairs])
    M = np.c_[px, np.ones(len(px))]; return np.linalg.lstsq(M, kmp, rcond=None)[0], px, kmp


def score():
    out = A / "score.json"; assert not out.exists(), "scored once"
    K, a = rd(KEY), rd(ANS); assert len(a) == len(K), f"{len(K) - len(a)} not answered"; res = []
    for q in K:
        v = a[str(q["n"])]; r = {"name": q["name"], "sheet": q["sheet"], "edition": q["edition"], "control": q["control"], "status": v["status"], "pairs": len(v["pairs"]), "secs": v["secs"]}
        if v["status"] == "done" and len(v["pairs"]) >= 3:
            fit, px, kmp = fit_pairs(q, v["pairs"]); loo = []
            for j in range(len(px)):
                keep = [x for x in range(len(px)) if x != j]; f = np.linalg.lstsq(np.c_[px[keep], np.ones(len(keep))], kmp[keep], rcond=None)[0]
                loo.append(1000 * float(np.hypot(*(np.r_[px[j], 1] @ f - kmp[j]))))
            spread = [float(np.ptp(px[:, 0]) / q["scan"][0]), float(np.ptp(px[:, 1]) / q["scan"][1])]
            r.update(loo_median_m=round(float(np.median(loo)), 1), loo_max_m=round(max(loo), 1), spread=[round(x, 2) for x in spread])
            r["placed"] = len(px) >= 6 and min(spread) >= .4 and r["loo_median_m"] <= 150 and r["loo_max_m"] <= 400
            r["gcps"] = [{"pixel": [round(float(x), 1), round(float(y), 1)], "lonlat": [round(float(c), 6) for c in lonlat_of(*k)]} for (x, y), k in zip(px, kmp)]
            v_ = verdict(q["edition"], q["sheet"]); ref = (v_["answer"] or {}).get("gcps") or ((v_["answer"] or {}).get("nearest") or {}).get("gcps") if isinstance((v_["answer"] or {}).get("nearest"), dict) or (v_["answer"] or {}).get("gcps") else None
            if ref:   # the run's placement (controls) or claim (the rest), against the hand fit, at the run's corner pixels
                d = [1000 * float(np.hypot(*(np.r_[g["pixel"], 1] @ fit - np.array(km_of(*g["lonlat"]))))) for g in ref]; r["from_run_m"] = round(max(d), 1)
        else: r["placed"] = False
        res.append(r)
    ctl = [r for r in res if r["control"]]; counts = all(r.get("from_run_m") is not None and r["from_run_m"] <= 150 for r in ctl)
    out.write_text(json.dumps({"sitting_counts": counts, "sheets": res}, indent=1, ensure_ascii=False))
    print("controls:", [(r["name"], r.get("from_run_m"), r.get("loo_median_m")) for r in ctl], "->", "the sitting counts" if counts else "NOT counted")
    for r in res:
        if not r["control"]: print(f"{r['name'][:22]:24}{r['status']:7}{r['pairs']:3} pairs  loo {r.get('loo_median_m')}/{r.get('loo_max_m')} m  spread {r.get('spread')}  from claim {r.get('from_run_m')}  -> {'PLACED' if r['placed'] and counts else 'stays'}")


if __name__ == "__main__":
    if sys.argv[1] == "page": print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
    else: {"draw": draw, "score": score}[sys.argv[1]]()
