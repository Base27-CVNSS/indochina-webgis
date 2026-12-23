"""Pick one of three places for far blind clicks (rule: docs/research/pick-three.md).
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/pick_three.py draw | serve | score
Page: http://127.0.0.1:8841 . Run from the vma-indochine root. Local pictures; today's map is loaded by the browser."""
import io, json, math, random, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import blind_targeted as T

A, M, B, RT, L = T.A, T.M, T.B, T.RT, T.L
W = M.ROOT / "pick-three"; PORT = 8841; SEED = "pick3"; FAR, NEAR, KM, JIT = 1500, 150, 2400, 250
TABLE = ("blind-561", "blind-print", "harm-test-325", "blind-mixed")

def points():
    out = []
    for f in ("blind-targeted", *TABLE, *(f for f in T.SHOWN if f not in TABLE)):
        for s, v in json.loads((M.ROOT / f / "points.json").read_text())["sheets"].items():
            for ed in ("1st", "2nd"):
                if (ed, s) not in A.pub or not v["pairs"]: continue
                ann = L[ed]["ann"][s]
                for i, (p, m) in enumerate(zip(v["pairs"], T.misses(ann, v["pairs"]))):
                    out.append(dict(test=f, ed=ed, sheet=s, name=A.pub[ed, s], i=i, pixel=p["pixel"], clicked=p["modern"], miss=round(float(m))))
    return out

def ll(xy): lon, lat = RT.FWD.transform(float(xy[0]), float(xy[1]), direction="INVERSE"); return [lat, lon]
def polar(d, a): return np.array([d * math.cos(a), d * math.sin(a)])

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    P = points(); rng = random.Random(SEED); tier = lambda p: 0 if p["test"] == "blind-targeted" else 1 if p["test"] in TABLE else 2
    far = [p for p in P if p["miss"] >= FAR]; rng.shuffle(far); far.sort(key=tier); far = far[:40]; used = {p["sheet"] for p in far}
    near = [p for p in P if p["miss"] <= NEAR and p["sheet"] not in used]; rng.shuffle(near); ctl = []
    for p in near:
        if len(ctl) < 20 and p["sheet"] not in used: ctl.append(p); used.add(p["sheet"])
    items = [dict(p, kind="far") for p in far] + [dict(p, kind="control") for p in ctl]; rng.shuffle(items)
    for p in items:
        here = RT.bonne(B.warp(L[p["ed"]]["ann"][p["sheet"]])(np.array([p["pixel"]], float)))[0]; a = rng.uniform(0, 2 * math.pi)
        if p["kind"] == "far":
            c = RT.bonne(np.array([[p["clicked"][1], p["clicked"][0]]]))[0]; v = c - here; t = math.atan2(v[1], v[0])
            place = {"sheet": here, "clicked": c, "decoy": here + polar(np.hypot(*v), t + rng.choice([-1, 1]) * rng.uniform(math.pi / 3, math.pi))}
        else:
            b = a + rng.choice([-1, 1]) * rng.uniform(math.pi / 3, math.pi)
            place = {"sheet": here, "decoy": here + polar(rng.choice(far)["miss"], a), "decoy2": here + polar(rng.choice(far)["miss"], b)}
        order = list(place); rng.shuffle(order); p["order"] = order
        p["views"] = [ll(place[k] + polar(JIT * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi))) for k in order]
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!answers.json\n!score.json\n!.gitignore\n")
    out.write_text(json.dumps(dict(seed=SEED, far_available=sum(p["miss"] >= FAR for p in P), items=items), indent=1, ensure_ascii=False))
    from collections import Counter; print(Counter((p["kind"], p["test"]) for p in items))

def crop(p):
    """4.2 km of the old sheet around the spot, the 2.4 km circle of the views dashed, the spot ringed."""
    ann = L[p["ed"]]["ann"][p["sheet"]]; full = ann["items"][0]["target"]["source"]["width"]
    c = [f for d in ("pictures", "pics") for f in M.ROOT.glob(f"*/{d}/{p['sheet']}.jpg") if abs(Image.open(f).width - full / 2) <= 2]
    im = Image.open(c[0]).convert("RGB"); k = im.width / full; x, y = np.array(p["pixel"]) * k
    q = RT.bonne(B.warp(ann)(np.array([p["pixel"], [p["pixel"][0] + 300, p["pixel"][1]]], float))); ppm = 300 * k / np.hypot(*(q[1] - q[0]))
    r = 2100 * ppm; S = 900; im = im.crop([round(v) for v in (x - r, y - r, x + r, y + r)]).resize((S, S), Image.LANCZOS); g = ImageDraw.Draw(im); m = S / 2; R = S * KM / 2 / 4200
    for a in range(0, 360, 12): g.arc([m - R, m - R, m + R, m + R], a, a + 7, fill="#d0006f", width=4)
    g.ellipse([m - 16, m - 16, m + 16, m + 16], outline="#d0006f", width=5); b = io.BytesIO(); im.save(b, "JPEG", quality=90); return b.getvalue()

PAGE = """<!doctype html><meta charset=utf-8><title>Pick one of three</title>
<link rel=stylesheet href=https://unpkg.com/leaflet@1.9.4/dist/leaflet.css><script src=https://unpkg.com/leaflet@1.9.4/dist/leaflet.js></script>
<style>body{font:15px system-ui;margin:0;padding:10px 14px;background:#f4f4f0;color:#111}#do{font-size:20px;font-weight:bold;margin:4px 0 8px}
#row{display:grid;grid-template-columns:repeat(2,min(46vh,48vw));gap:8px 16px;justify-content:center}.c{text-align:center;font-weight:bold}
.v,#old{width:min(41vh,46vw);height:min(41vh,46vw);margin:auto;background:#ddd}.v{border-radius:50%;overflow:hidden;cursor:pointer}#old{display:block}
.k{font:12px ui-monospace,monospace;background:#ddd;padding:1px 5px}.leaflet-control-container{display:none}</style>
<div id=pos></div><div id=do>Loading…</div>
<div id=row><div class=c>OLD SHEET<img id=old></div><div class=c>1<div class=v id=m0></div></div><div class=c>2<div class=v id=m1></div></div><div class=c>3<div class=v id=m2></div></div></div>
<p><span class=k>1</span> <span class=k>2</span> <span class=k>3</span> the match · <span class=k>0</span> cannot tell · <span class=k>u</span> undo · <span class=k>s</span> satellite / contours / street map: <span id=which></span><br>
The dashed ring on the old sheet is about as wide as each round view. Each view may sit up to 250 m off. Rivers may have moved; roads are often new.</p>
<script>
const $=i=>document.getElementById(i),U=[['satellite + labels','https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}',20],['satellite (Esri)','https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',18],['contour map','https://a.tile.opentopomap.org/{z}/{x}/{y}.png',17],['street map','https://tile.openstreetmap.org/{z}/{x}/{y}.png',19]];
let b=0,S=null,busy=false;const M=[0,1,2].map(i=>L.map('m'+i,{zoomSnap:0,dragging:false,scrollWheelZoom:false,doubleClickZoom:false,touchZoom:false,boxZoom:false,keyboard:false,attributionControl:false}).setView([16,106],13));let T=[];
function base(){T.forEach(t=>t.remove());T=M.map(m=>L.tileLayer(U[b][1],{maxZoom:20,maxNativeZoom:U[b][2]}).addTo(m));$('which').textContent=U[b][0]}
async function load(){S=await(await fetch('/state')).json();if(S.end){$('do').textContent='All done. Tell Claude you are done.';$('row').style.visibility='hidden';$('pos').textContent='';return}
$('row').style.visibility='';$('pos').textContent=`${S.n} of ${S.of}`;$('do').textContent='Which round view shows the ringed place?';$('old').src='/old/'+S.id;
M.forEach((m,i)=>{m.invalidateSize();const w=m.getSize().x;m.setView(S.views[i],Math.log2(156543.034*Math.cos(S.views[i][0]*Math.PI/180)*w/2400),{animate:false})});busy=false}
async function act(a){if(busy||(!S))return;busy=true;await fetch('/act',{method:'POST',body:JSON.stringify({id:S.id,a})});load()}
M.forEach((m,i)=>$('m'+i).addEventListener('click',()=>S&&!S.end&&act(i+1)));
document.addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.repeat)return;if(e.key=='s'){b=(b+1)%U.length;base()}else if(e.key=='u')act('undo');else if('0123'.includes(e.key)&&S&&!S.end)act(+e.key)});
base();load();addEventListener('resize',load)</script>"""

def serve():
    D = json.loads((W / "draw.json").read_text())["items"]; F = W / "answers.json"; lock = threading.Lock(); pic = {}
    get = lambda: json.loads(F.read_text()) if F.exists() else []
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def out(self, b, t="application/json"):
            self.send_response(200); self.send_header("Content-Type", t); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            if self.path == "/": return self.out(PAGE.encode(), "text/html; charset=utf-8")
            if self.path == "/state":
                n = len(get()); return self.out(json.dumps(dict(end=True) if n >= len(D) else dict(id=n, n=n + 1, of=len(D), views=D[n]["views"])).encode())
            if self.path.startswith("/old/"):
                n = int(self.path.split("/")[-1])
                with lock:
                    if n not in pic: pic[n] = crop(D[n])
                return self.out(pic[n], "image/jpeg")
            self.send_error(404)
        def do_POST(self):
            q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with lock:
                a = get()
                if q["a"] == "undo": a = a[:-1]
                elif q["id"] == len(a) and q["a"] in (0, 1, 2, 3): a.append(dict(pick=q["a"], t=time.strftime("%Y-%m-%dT%H:%M:%S")))
                F.write_text(json.dumps(a))
            self.out(b"{}")
    print(f"http://127.0.0.1:{PORT}/", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    D = json.loads((W / "draw.json").read_text())["items"]; a = json.loads((W / "answers.json").read_text()); assert len(a) == len(D), "the sitting is not over"
    rows = [dict({k: p[k] for k in ("kind", "test", "ed", "sheet", "name", "i", "miss")}, pick=None if not x["pick"] else p["order"][x["pick"] - 1].rstrip("2")) for p, x in zip(D, a)]
    from collections import Counter
    c = [r["pick"] for r in rows if r["kind"] == "control"]; f = [r["pick"] for r in rows if r["kind"] == "far"]; ans = [x for x in c if x]; fa = [x for x in f if x]
    ok = len(ans) >= 18 and ans.count("sheet") >= .9 * len(ans); ok2 = not fa or fa.count("decoy") <= .1 * len(fa)
    res = dict(controls=dict(shown=len(c), answered=len(ans), right=ans.count("sheet")), far={str(k): v for k, v in Counter(f).items()}, controls_pass=ok, decoys_pass=ok2, verdicts_used=ok and ok2)
    out.write_text(json.dumps(dict(result=res, rows=rows), indent=1, ensure_ascii=False)); print(json.dumps(res, indent=1))
    for r in rows:
        if r["kind"] == "far": print(r["ed"], r["name"], r["test"], r["miss"], "->", {"sheet": "click wrong", "clicked": "click stands"}.get(r["pick"], "open"))

if __name__ == "__main__": globals()[sys.argv[1]]()
