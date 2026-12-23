"""Look at the bent 2nd-edition sheets in the VMA viewer, on this Mac only (the bend failed its test: docs/research/blind-test-bend.md).
Relays a running VMA dev server (default port 5188), read only, and swaps in the bent placement. Nothing is written anywhere on the site.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/bend_preview.py make | serve [dev port]
Run from the vma-indochine root. Page: http://localhost:8840/compare"""
import copy, io, json, sys, threading, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
import blind_bend as T

OUT, B, RT, AA = T.W / "bent", T.B, T.RT, T.AA; NOW, BENT = 8839, 8840

def make():
    """Same corners on the scan; a 9 x 11 net of control points carries the bend."""
    F = T.RB.field()[0]; OUT.mkdir(exist_ok=True); u, v = [x.ravel() for x in np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 11))]; n, worst = 0, 0
    for s in T.RB.SIDS:
        a = T.ann(s)
        try: px = T.at(s)(u, v)
        except AssertionError: continue
        g = RT.bonne(B.warp(a)(px)); c = F(g)
        if np.hypot(*c.T).max() == 0: continue
        ll = np.c_[RT.FWD.transform(*(g - c).T, direction="INVERSE")]; b = copy.deepcopy(a); worst = max(worst, float(np.hypot(*(RT.bonne(ll) - (g - c)).T).max()))
        b["items"][0]["body"]["features"] = [{"type": "Feature", "properties": {"resourceCoords": [round(float(x), 1) for x in p]}, "geometry": {"type": "Point", "coordinates": [round(float(x), 6) for x in q]}} for p, q in zip(px, ll)]
        b["items"][0]["body"]["transformation"] = {"type": "thinPlateSpline"}; (OUT / f"{s}.json").write_text(json.dumps(b)); n += 1
    P = json.loads((T.W / "points.json").read_text())["sheets"]; d = json.loads((T.W / "draw.json").read_text()); rows = []
    for s, v in P.items():
        for i, p in enumerate(v["pairs"]):
            t = RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]; miss = [float(np.hypot(*(RT.bonne(B.warp(x)(np.array([p["pixel"]], float)))[0] - t))) for x in (T.ann(s), json.loads((OUT / f"{s}.json").read_text()))]
            rows.append(dict(id=s, i=i, name=d["names"][s], at=p["modern"], now=round(miss[0]), bent=round(miss[1])))
    rows.sort(key=lambda r: r["bent"] - r["now"]); (OUT / "list.json").write_text(json.dumps(rows)); print("bent sheets", n, "clicks", len(rows), "worst round trip m", round(worst, 3))

PAGE = """<!doctype html><meta charset=utf-8><title>Bent or not</title><style>
body{font:15px system-ui;margin:0;height:100vh;display:flex;flex-direction:column}#h{padding:8px 12px;display:flex;gap:14px;align-items:center}button,select{font:inherit}
#r{flex:1;display:flex;gap:6px;min-height:0}.p{flex:1;display:flex;flex-direction:column;min-width:0}.p b{padding:2px 12px}.f{position:relative;flex:1}iframe{border:0;width:100%;height:100%}
.x{position:absolute;left:calc(50% - 9px);top:calc(50% + 3px);width:34px;height:34px;margin:-19px;border:2px solid #e00;border-radius:50%;pointer-events:none}#c{width:190px;height:190px;position:fixed;left:calc(50% - 95px);bottom:56px;border:2px solid #e00;background:#fff}
</style><div id=h><button id=a>&larr;</button><select id=s></select><button id=z>&rarr;</button><span>Red ring = where the spot in the small picture really is today. The sheet is right when that spot sits inside the ring. Drop button = see today's map underneath.</span></div>
<div id=r><div class=p><b id=n></b><div class=f><iframe id=l></iframe><div class=x></div></div></div><div class=p><b id=m></b><div class=f><iframe id=q></iframe><div class=x></div></div></div></div><img id=c>
<script>const g=i=>document.getElementById(i);let L=[],k=0;function go(j){k=(j+L.length)%L.length;const r=L[k],u=`/explore?map=${r.id}#@${r.at[0].toFixed(5)},${r.at[1].toFixed(5)},14z`;
for(const[f,p]of[['l',NOW],['q',BENT]]){const o=g(f),e=o.cloneNode();e.src='http://localhost:'+p+u;o.replaceWith(e)}g('s').value=k;g('n').textContent=`NOW (live): ${r.now} m off`;g('m').textContent=`BENT: ${r.bent} m off`;g('c').src=`/crop/${r.id}/${r.i}`}
fetch('/list').then(r=>r.json()).then(j=>{L=j;g('s').innerHTML=L.map((r,i)=>`<option value=${i}>${i+1}. ${r.name}: ${r.now} \\u2192 ${r.bent} m ${r.bent<r.now?'better':'WORSE'}</option>`).join('');go(0)});
g('a').onclick=()=>go(k-1);g('z').onclick=()=>go(k+1);g('s').onchange=e=>go(+e.target.value)</script>""".replace("NOW]", f"{NOW}]").replace("BENT]", f"{BENT}]")

def handler(dev, bent):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def out(self, code, body, kind):
            self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            path = self.path.split("?")[0]; s = path.split("/")
            if bent and path == "/compare": return self.out(200, PAGE.encode(), "text/html; charset=utf-8")
            if bent and path == "/list": return self.out(200, (OUT / "list.json").read_bytes(), "application/json")
            if bent and s[1] == "crop" and s[2] in SIZES:
                from PIL import Image, ImageDraw
                p = json.loads((T.W / "points.json").read_text())["sheets"][s[2]]["pairs"][int(s[3])]["pixel"]; im = Image.open(T.W / "pictures" / f"{s[2]}.jpg").convert("RGB"); k = im.width / SIZES[s[2]][0]; x, y = p[0] * k, p[1] * k
                im = im.crop((int(x - 110), int(y - 110), int(x + 110), int(y + 110))); ImageDraw.Draw(im).ellipse((98, 98, 122, 122), outline=(230, 0, 0), width=2); b = io.BytesIO(); im.save(b, "JPEG"); return self.out(200, b.getvalue(), "image/jpeg")
            if bent and len(s) == 5 and s[1:3] == ["api", "maps"] and s[4] == "annotation" and (OUT / f"{s[3]}.json").resolve().parent == OUT.resolve() and (OUT / f"{s[3]}.json").exists(): return self.out(200, (OUT / f"{s[3]}.json").read_bytes(), "application/json")
            q = urllib.request.Request(f"http://localhost:{dev}{self.path}", headers={h: self.headers[h] for h in ("Accept", "User-Agent") if self.headers[h]})
            try: r = urllib.request.urlopen(q, timeout=60)
            except urllib.error.HTTPError as e: r = e
            try: self.out(r.status, r.read(), r.headers.get("Content-Type", "application/octet-stream"))     # its other headers (framing, cookies) are left out
            except (BrokenPipeError, ConnectionResetError): pass
    return H

if __name__ == "__main__":
    if sys.argv[1] == "make": make()
    else:
        dev = int(sys.argv[2]) if len(sys.argv) > 2 else 5188; SIZES = T.setup()[1]
        for port, b in ((NOW, False), (BENT, True)): s = ThreadingHTTPServer(("127.0.0.1", port), handler(dev, b)); threading.Thread(target=s.serve_forever).start()
        print(f"http://localhost:{BENT}/compare", flush=True)
