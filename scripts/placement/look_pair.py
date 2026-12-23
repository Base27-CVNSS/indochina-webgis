"""Does a sheet lie where its print says? Two maps in step, same ground or not (rule: docs/research/look-12.md, second sitting).

    VMA_MAIN=... PYTHONPATH=work/placement TRAIN_PYTHON scripts/placement/look_pair.py draw | page | take"""

import json, random, sys
from http.server import ThreadingHTTPServer
import numpy as np
from PIL import Image
import look_place as L
from look_place import H, W, cut, modules, rd, share, store
from vma_place.paths import REPO
from vma_place.shape import CORNERS

A = REPO / "work/placement/answers/looks-2026-12-21-b"; L.PICS, L.DRAW, L.ANSWERS, KEY = A / "pictures", A / "draw.json", A / "answers.json", A / "key.json"
SEED, PORT, PX, L.KEYS = 20261222, 8847, 50, "ynu"                # PX: pixels for one km


def source(ed, i):
    """(the box around the frame, the width it is read at): half size where it is saved."""
    q = {c: v["px"] for c, v in store.load(ed, "corners", i)["answer"].items()}; x, y = zip(*q.values()); w, h = store.load(ed, "cut", i)["answer"]["scan"]
    b = [max(0, int(min(x))), max(0, int(min(y)))]; b += [min(w, int(max(x)) + 1) - b[0], min(h, int(max(y)) + 1) - b[1]]
    n = {k: sum(not p.exists() for _, p in cut.tile_files(i, b, k)) for k in (int(b[2] / 2.1), int(b[2] / 4.2))}; k = min(n, key=n.get); return q, b, k, n[k]


def on_grid(ed, i, frame, window):
    """(a sheet drawn on the window's km grid, where it has map). Its corners lie at the frame's corners."""
    q, b, k, _ = source(ed, i); im = cut.picture(i, cut.cut(i, {"map": (b, k)})["map"]).convert("RGB"); s = im.width / b[2]
    at = {"NW": (frame[0], frame[3]), "NE": (frame[1], frame[3]), "SE": (frame[1], frame[2]), "SW": (frame[0], frame[2])}; M, v = [], []
    for c in CORNERS:
        X, Y = (at[c][0] - window[0]) * PX, (window[3] - at[c][1]) * PX; x, y = (q[c][0] - b[0]) * s, (q[c][1] - b[1]) * s
        M += [[X, Y, 1, 0, 0, 0, -x * X, -x * Y], [0, 0, 0, X, Y, 1, -y * X, -y * Y]]; v += [x, y]
    size = round((window[1] - window[0]) * PX), round((window[3] - window[2]) * PX); out = im.transform(size, Image.PERSPECTIVE, np.linalg.solve(np.array(M, float), np.array(v, float)), Image.BICUBIC)
    mask = Image.new("L", size, 0); mask.paste(255, tuple(round(n) for n in ((frame[0] - window[0]) * PX, (window[3] - frame[3]) * PX, (frame[1] - window[0]) * PX, (window[3] - frame[2]) * PX))); return out, mask


def draw():
    assert not L.DRAW.exists(), "the draw is made once"
    cut.tools(); rng = random.Random(SEED); placed, frames, ed = {}, {}, {}; names = rd(L.INPUT / "sheet-names.json")["names"]
    for e in ("1st", "2nd"):
        for i in modules.sheets(modules.edition(e), None):
            r = store.load(e, "verdict", i); a = r["answer"]; ed[i] = e; f = a["frame"] or (a["nearest"] or {}).get("frame")
            if f: frames[i] = f
            if not r["declined"]: placed[i] = f
    asked = [next(i for i in ed if i.startswith(a)) for a in L.ASKED]; used = {k["sheet"] for k in rd(L.KEY)}
    over = lambda f: sorted((j for j, g in placed.items() if ed[j] == "2nd" and share(f, g) > .02), key=lambda j: share(f, placed[j]))      # the best one is drawn last, on top
    full = lambda f: sum(max(0, min(f[1], g[1]) - max(f[0], g[0])) * max(0, min(f[3], g[3]) - max(f[2], g[2])) for g in (placed[j] for j in over(f))) / ((f[1] - f[0]) * (f[3] - f[2]))
    Q = [{"sheet": i, "trap": False, "shown": frames[i], "right": over(frames[i])} for i in asked]
    pool = sorted(i for i, f in placed.items() if ed[i] == "1st" and i not in used and f[1] - f[0] == W and f[3] - f[2] == H and not source("1st", i)[3]); rng.shuffle(pool); n = 0
    for i in pool:
        if n == 8: break
        x, y = rng.choice([(-W, 0), (W, 0), (0, -H), (0, H)]); f = [placed[i][0] + x, placed[i][1] + x, placed[i][2] + y, placed[i][3] + y]; relief = n >= 6; right = [] if relief else over(f)
        if full(f) < .95 or any(source("2nd", j)[3] for j in right): continue          # it must have as much to look at as a true pair
        Q.append({"sheet": i, "trap": True, "shown": f, "right": right}); n += 1
    assert n == 8; rng.shuffle(Q)
    need = {i for q in Q for i in (q["sheet"], *q["right"])}; tiles = sum(source(ed[i], i)[3] for i in need); print(len(need), "sheets,", tiles, "tiles not saved")
    if tiles > cut.left: sys.exit(f"to fetch them: VMA_DOWNLOAD={tiles}")
    L.PICS.mkdir(parents=True); sizes = []
    for n, q in enumerate(Q):
        q["n"], q["name"], f = n, names[q["sheet"]], q["shown"]
        left, _ = on_grid(ed[q["sheet"]], q["sheet"], f, f)                            # as if it lay where it is shown
        if q["right"]:
            right = Image.new("RGB", left.size, (205, 205, 205))
            for j in q["right"]: right.paste(*(lambda p: (p[0], (0, 0), p[1]))(on_grid("2nd", j, placed[j], f)))
        else: right = L.ground_picture(f, L.rivers([f])).resize(left.size, Image.LANCZOS)
        left.save(L.PICS / f"{n}-0.jpg", quality=85); right.save(L.PICS / f"{n}-1.jpg", quality=85); sizes.append(left.size); q["right_names"] = [names[j] for j in q["right"]]
    KEY.write_text(json.dumps(Q, indent=1, ensure_ascii=False)); L.DRAW.write_text(json.dumps({"questions": len(Q), "sizes": sizes})); print(len(Q), "questions")


L.PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Same ground?</title><style>
*{box-sizing:border-box}body{font:16px system-ui;margin:0;background:#f4f4f0;color:#111;height:100vh;display:flex;flex-direction:column;overflow:hidden}
header,footer{padding:7px 14px;display:flex;gap:20px;align-items:center;flex-wrap:wrap}main{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:0 6px}
.p{position:relative;overflow:hidden;background:#777;cursor:grab;touch-action:none}.p.d{cursor:grabbing}.p img{position:absolute;left:0;top:0;transform-origin:0 0;max-width:none;user-select:none;-webkit-user-drag:none}
.x,.y{position:absolute;background:#e00;pointer-events:none;z-index:2}.x{width:34px;height:2px;margin:-1px 0 0 -17px}.y{width:2px;height:34px;margin:-17px 0 0 -1px}
button{font:inherit;padding:6px 16px;cursor:pointer}kbd{font:14px ui-monospace,monospace;background:#ddd;padding:1px 7px;border-radius:3px;color:#111}#msg{color:#a00}</style></head><body>
<header><b id="pos"></b><span>Do both maps show <b>the same ground</b>? The two crosses stand on the same point: is the same village, river bend or coast under both?</span><span id="msg" role="status"></span></header>
<main><div class="p"><img alt="the sheet"><i class="x"></i><i class="y"></i></div><div class="p"><img alt="the map at that place"><i class="x"></i><i class="y"></i></div></main>
<footer><button data-a="y">Same <kbd>y</kbd></button><button data-a="n">Different <kbd>n</kbd></button><button data-a="u">Can't tell <kbd>u</kbd></button><span><kbd>←</kbd> back</span><span>Scroll to zoom, drag to move: both maps follow.</span></footer>
<script>
let S=[],Z=[],k=0,t0=0,busy=false,s=1,x=0,y=0,cx=0,cy=0,drag=null;const $=i=>document.getElementById(i),P=[...document.querySelectorAll('.p')],I=P.map(p=>p.querySelector('img'));
const size=()=>P[0].getBoundingClientRect();
function put(){const r=size(),w=Z[k][0]*s,h=Z[k][1]*s;x=Math.min(r.width*.5,Math.max(r.width*.5-w,x));y=Math.min(r.height*.5,Math.max(r.height*.5-h,y));I.forEach(i=>i.style.transform=`translate(${x}px,${y}px) scale(${s})`);
P.forEach(p=>{for(const q of p.querySelectorAll('i')){q.style.left=cx+'px';q.style.top=cy+'px'}})}
function fit(){const r=size();s=Math.min(r.width/Z[k][0],r.height/Z[k][1]);x=(r.width-Z[k][0]*s)/2;y=(r.height-Z[k][1]*s)/2;cx=r.width/2;cy=r.height/2;put()}
function zoom(f){const r=size(),n=Math.min(4,Math.max(Math.min(r.width/Z[k][0],r.height/Z[k][1]),s*f));x=cx-(cx-x)*n/s;y=cy-(cy-y)*n/s;s=n;put()}
P.forEach(p=>{const at=e=>{const r=p.getBoundingClientRect();cx=e.clientX-r.left;cy=e.clientY-r.top};
p.onwheel=e=>{e.preventDefault();at(e);zoom(Math.exp(-e.deltaY*(e.ctrlKey?.01:.002)))};p.onpointerdown=e=>{p.setPointerCapture(e.pointerId);drag=[e.clientX-x,e.clientY-y];p.classList.add('d')};
p.onpointermove=e=>{at(e);if(drag){x=e.clientX-drag[0];y=e.clientY-drag[1]}put()};p.onpointerup=p.onpointercancel=()=>{drag=null;p.classList.remove('d')}});
const word={y:'same',n:'different',u:"can't tell"};
function show(){$('pos').textContent=(k+1)+' / '+S.length;I.forEach((i,m)=>{i.width=Z[k][0];i.height=Z[k][1];i.src='/img/'+k+'-'+m});fit();$('msg').textContent=S.every(v=>v!==null)?'All done. Tell Claude you are done.':S[k]?'answered: '+word[S[k]]:'';t0=performance.now()}
async function save(a){if(busy)return;busy=true;try{const r=await fetch('/answer',{method:'POST',body:JSON.stringify({n:k,answer:a,secs:(performance.now()-t0)/1000})});if(!r.ok)throw 0;S[k]=a;if(k<S.length-1)k++;show()}catch(e){$('msg').textContent='Not saved. Press the key again.'}busy=false}
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{b.blur();save(b.dataset.a)});
document.addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.repeat)return;if(word[e.key])save(e.key);else if(e.key=='+'||e.key=='=')zoom(1.4);else if(e.key=='-')zoom(1/1.4);else if(e.key=='ArrowLeft'&&k>0){k--;show()}else if(e.key=='ArrowRight'&&k<S.length-1){k++;show()}});
addEventListener('resize',()=>S.length&&fit());
Promise.all(['/state','/sizes'].map(u=>fetch(u).then(r=>r.json()))).then(([a,z])=>{S=a;Z=z;k=Math.max(0,S.indexOf(null));show()});
</script></body></html>"""


class Page(L.Page):
    def do_GET(self): return self.send(200, json.dumps(rd(L.DRAW)["sizes"]).encode()) if self.path == "/sizes" else super().do_GET()


def take():
    a, K = rd(L.ANSWERS), rd(KEY); assert len(a) == len(K), f"{len(K) - len(a)} not answered"; bad = 0
    for q in sorted(K, key=lambda q: q["trap"]): v = a[str(q["n"])]; bad += q["trap"] and v["answer"] == "y"; print(q["name"], q["sheet"][:8], "TRAP" if q["trap"] else "asked", {"y": "same", "n": "different", "u": "cannot tell"}[v["answer"]], v["secs"], v.get("before", ""), sep=" | ")
    print("traps called the same:", bad, "of 8 ->", ["the sitting counts", "ask again with new traps"][bad] if bad < 2 else "the answers are not used")


if __name__ == "__main__":
    if sys.argv[1] == "page": print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), Page).serve_forever()
    else: {"draw": draw, "take": take}[sys.argv[1]]()
