"""Second question on Ron (W) and Than-Poun (W): does the map go on across the edge? (rule: docs/research/degree-lines-12.md, "Asked again")

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/placement python3 scripts/placement/degree_join.py draw | page"""
import json, random, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, ImageDraw
import degree_lines as D, degree_look as K, look_pair as P
from vma_place.paths import REPO
A = REPO / "work/placement/answers/degree-join"; KEY, ANS, PICS = A / "key.json", A / "answers.json", A / "pictures"; P.PX = 40; PORT = 8854; DEPTH = 9


def band(side, f, ed_i, sheet, aff, other, ed, placed, gcps):
    """The two sheets along one side of the first: 9 km deep on each, a red tick at both ends of the joint."""
    if side == "S": w = [f[0], f[1], f[2] - DEPTH, f[2] + DEPTH]
    else: w = [f[1] - DEPTH, f[1] + DEPTH, f[2], f[3]]
    g = [f[0], f[1], f[2] - 50, f[2]] if side == "S" else [f[1], f[1] + 37.5, f[2], f[3]]; b = K.affine_of(other, gcps[other], placed[other]); b[:, 2] += (g[0] - placed[other][0], g[2] - placed[other][2])
    im = Image.new("RGB", (round((w[1] - w[0]) * P.PX), round((w[3] - w[2]) * P.PX)), (205, 205, 205))
    for s, a, q in ((other, b, g), (sheet, aff, f)): p, m = K.on_window(s, a, w, q); im.paste(p, (0, 0), m)
    if side == "E": im = im.rotate(90, expand=True)
    d = ImageDraw.Draw(im); y = im.height // 2; d.line([(0, y), (26, y)], fill="red", width=5); d.line([(im.width - 26, y), (im.width, y)], fill="red", width=5); return im


def draw():
    assert not KEY.exists(); rng = random.Random(20261224); ed, placed, gcps = K.load_run(); L = K.LEFT; at = {(ed[i], *f): i for i, f in placed.items()}; Q = []
    for n, side, e, cell, f in (("Ron (W)", "E", "1st", (37.5, 75.0, 50.0, 100.0), [0, 37.5, 50, 100]), ("Than-Poun (W)", "S", "2nd", (150.0, 187.5, 450.0, 500.0), [150, 187.5, 500, 550])):
        Q.append({"name": n, "side": side, "trap": False, "sheet": L[n]["sheet"], "aff": L[n]["affine_half_px_to_km"], "frame": f, "other": at[(e, *cell)]})
    used = {q["sheet"] for p in (REPO / "work/placement/answers").glob("*look*/key.json") for q in D.rd(p)}; pool = sorted(i for i, f in placed.items() if f[1] - f[0] == 37.5 and f[3] - f[2] == 50 and i not in used); rng.shuffle(pool)
    for want, n in (("good", 3), ("trap", 6)):
        for i in pool:
            if n == 0: break
            f = placed[i]; side = "SE"[n % 2]; c = (f[0], f[1], f[2] - 50, f[2]) if side == "S" else (f[1], f[1] + 37.5, f[2], f[3]); o = at.get((ed[i], *c))
            if o is None or i in {q["sheet"] for q in Q} or not K.saved(i) or not K.saved(o): continue
            if want == "trap":                                                              # the sheet one further along instead of the neighbour
                s = rng.choice((-1, 1)); c = (c[0] + s * 37.5, c[1] + s * 37.5, c[2], c[3]) if side == "S" else (c[0], c[1], c[2] + s * 50, c[3] + s * 50); o = at.get((ed[i], *c))
                if o is None or not K.saved(o): continue
            Q.append({"name": D.NAME[i], "side": side, "trap": want == "trap", "control": want == "good", "sheet": i, "aff": K.affine_of(i, gcps[i], f).tolist(), "frame": f, "other": o}); n -= 1
    rng.shuffle(Q); PICS.mkdir(parents=True)
    for n, q in enumerate(Q): q["n"] = n; q["other_name"] = D.NAME[q["other"]]; band(q["side"], q["frame"], None, q["sheet"], q["aff"], q["other"], ed, placed, gcps).save(PICS / f"{n}.jpg", quality=88)
    KEY.write_text(json.dumps(Q, indent=1, ensure_ascii=False)); (A / ".gitignore").write_text("pictures/\n"); print(len(Q), "pictures")


PAGE = """<!doctype html><html lang=en><meta charset=utf-8><title>Does the map go on?</title><style>body{font:17px system-ui;margin:0;background:#f4f4f0;height:100vh;display:flex;flex-direction:column}header,footer{padding:9px 14px}main{flex:1;min-height:0;overflow:auto;display:flex}img{margin:auto;max-width:100%;max-height:100%}img.z{max-width:none;max-height:none;margin:0}kbd{background:#ddd;padding:1px 7px}</style>
<header><b id=p></b> Two sheets meet between the red marks. <b>Do roads, rivers and hills go on across the joint?</b> Click the picture to enlarge.</header><main><img id=i alt="two sheets joined"></main><footer><kbd>y</kbd> yes &nbsp; <kbd>n</kbd> no &nbsp; <kbd>u</kbd> can't tell &nbsp; <kbd>&larr;</kbd> back &nbsp; <b id=m role=status></b></footer>
<script>let k=0,N=0,t=0;const e=i=>document.getElementById(i);function s(){t=performance.now();e('p').textContent=(k+1)+' / '+N;e('i').className='';e('i').src='/img/'+k}
fetch('/n').then(r=>r.json()).then(d=>{N=d.n;k=Math.min(d.done,N-1);s();if(d.done>=N)e('m').textContent='All done. Tell Claude.'});e('i').onclick=()=>e('i').classList.toggle('z');
onkeydown=async v=>{if(v.repeat||v.metaKey||v.ctrlKey)return;if('ynu'.includes(v.key)){const r=await fetch('/a',{method:'POST',body:JSON.stringify({n:k,a:v.key,secs:(performance.now()-t)/1000})});if(!r.ok){e('m').textContent='Not saved, press again';return}if(k<N-1){k++;s()}else e('m').textContent='All done. Tell Claude.'}else if(v.key=='ArrowLeft'&&k){k--;s()}}</script></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, c, b, t="application/json"): self.send_response(c); self.send_header("Content-Type", t); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/": return self.out(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/n": return self.out(200, json.dumps({"n": len(D.rd(KEY)), "done": len(D.rd(ANS)) if ANS.exists() else 0}).encode())
        if self.path.startswith("/img/") and self.path[5:].isdigit() and (PICS / f"{int(self.path[5:])}.jpg").exists(): return self.out(200, (PICS / f"{int(self.path[5:])}.jpg").read_bytes(), "image/jpeg")
        self.out(404, b"")
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); a = D.rd(ANS) if ANS.exists() else {}
        if b["a"] not in "ynu" or int(b["n"]) not in range(len(D.rd(KEY))): return self.out(400, b"")
        o = a.get(str(b["n"])); a[str(b["n"])] = {"answer": b["a"], "secs": round(b["secs"], 1), "at": time.strftime("%FT%T"), **({"before": o} if o else {})}; ANS.write_text(json.dumps(a, indent=1)); self.out(200, b"{}")


if __name__ == "__main__":
    if sys.argv[1] == "draw": draw()
    else: print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
