"""True outlines of the 13 sheets whose map runs past the four corners, for display only: no position depends on them (docs/research/outlines-2026-12-21.md).
Traced by Claude on the 1,024-pixel pictures of the corner finder. NW, NE, SE, SW stand for the corners of run f; the rest are pixels of that picture.

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/outlines.py build | page"""
import json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; OUT = REPO / "work/placement/inputs/outlines.json"; A = REPO / "work/placement/answers/outlines"; IMG = REPO / "work/indochine-100k/corner-finder/img"; PORT = 8855
T = {  # clockwise from NW
 "7fe5e2ef": ["NE", "SE", (74,1183),(84,1150),(93,1110),(99,1060),(102,1020),(97,980),(88,940),(72,900),(60,870),(54,830),(50,800),(57,770),(75,745),(100,720),(108,700),(101,680),(88,640),(67,600),(52,560),(44,520),(41,480),(41,440),(45,400),(42,370),(40,330),(46,290),(58,265),(72,240),(88,200),(100,160),(116,118)],
 "75554cca": ["NW", "NE", "SE", "SW", (174,497),(150,480),(118,450),(93,425),(70,402),(58,375),(50,340),(44,300),(47,270),(57,235),(60,200),(62,160),(65,120),(69,97)],
 "e60aef9c": ["NW", "NE", (913,653),(936,673),(983,710),(983,723),(969,743),(959,757),(943,777),(947,797),(947,807),(936,820),(939,843),(921,870),(919,883),(943,913),(973,957),(989,993),(1009,1027),(1009,1060),(999,1077),(979,1087),(976,1127),(943,1160),(914,1187), "SE", "SW"],
 "85967c9c": ["NW", "NE", (898,275),(930,290),(943,310),(943,347),(960,387),(967,417),(983,443),(1009,477),(1007,490),(987,510),(980,527),(943,533),(900,545), "SE", "SW"],
 "17a0da3d": ["NW", "NE", "SE", "SW", (239,639),(228,652),(206,664),(181,674),(156,682),(147,649),(142,611),(138,583),(100,571),(69,555),(56,546),(55,518),(50,486),(56,449),(69,433),(103,405),(119,349),(131,299),(138,258),(170,258),(170,211),(239,211)],
 "a43b9aba": ["NW", "NE", "SE", "SW", (238,619),(209,639),(160,659),(149,625),(143,566),(115,555),(90,541),(62,531),(60,488),(58,456),(62,431),(78,418),(112,388),(124,338),(140,281),(143,246),(174,246),(179,200),(239,199)],
 "cca5f602": ["NW", "NE", (872,206),(976,205),(976,373),(872,375), "SE", "SW"],
 "8de9e954": ["NW", "NE", (909,220),(1014,219),(1015,381),(910,383), "SE", "SW"],
 "99adde4f": ["NW", "NE", (955,296),(1023,296),(1023,349),(955,349), "SE", "SW"],
 "a2104ba5": ["NW", "NE", "SE", "SW", (55,1234),(56,1031),(124,1031)],
 "49717028": ["NE", "SE", (87,965),(87,943),(69,918),(69,893),(50,880),(45,858),(56,839),(75,830),(63,811),(50,780),(41,758),(50,743),(44,711),(28,680),(24,643),(28,618),(31,605),(16,586),(19,561),(50,533),(78,511),(78,380),(79,85)],
 "130371ca": ["NE", "SE", (731,990),(720,1006),(708,988),(443,991),(432,1008),(420,1038),(412,1067),(371,1076),(334,1076),(287,1082),(271,1096),(237,1088),(215,1076),(184,1054),(171,1032),(146,1016),(78,1019),(46,998),(0,998),(0,985),(24,960),(34,916),(65,885),(90,841),(128,794),(143,760),(140,735),(128,691),(121,638),(103,619),(78,582),(137,538),(137,526),(146,504),(143,451),(162,435),(171,391),(190,366),(181,335),(193,310),(196,266),(206,197),(196,97)],
 "46410e03": ["NW", (306,114),(312,91),(353,78),(350,62),(369,37),(387,16),(406,22),(437,47),(475,69),(494,87),(531,112),(594,112),(625,103),(656,91),(675,62),(700,62),(725,75),(769,81),(775,103),(800,114), "NE", "SE", "SW"]}


def build():
    import contextlib, io
    sys.path.insert(0, str(REPO / "docs/paper-placement/journal"))
    with contextlib.redirect_stdout(io.StringIO()): import results_numbers as N
    from PIL import Image, ImageDraw
    from shapely.geometry import Polygon
    out = {}; (A / "pictures").mkdir(parents=True, exist_ok=True); (A / ".gitignore").write_text("pictures/\n")
    for n, (k, pts) in enumerate(T.items()):
        i = next(i for i in N.edge if i.startswith(k)); info = N.rd(IMG / f"{i}.info.json"); im = Image.open(IMG / f"{i}.jpg").convert("RGB"); sx, sy = info["width"] / im.width, info["height"] / im.height
        full = [[round(v) for v in N.corner[i][p]] if isinstance(p, str) else [round(p[0] * sx), round(p[1] * sy)] for p in pts]; box = Polygon([N.corner[i][c] for c in ("NW", "NE", "SE", "SW")]); P = Polygon(full); assert P.is_valid, N.name[i]
        out[i] = {"name": N.name[i], "edition": N.ed[i], "outline_px": full, "added_percent": round(100 * P.difference(box).area / box.area, 1), "removed_percent": round(100 * box.difference(P).area / box.area, 1)}
        q = [(x / sx, y / sy) for x, y in full]; m = Image.new("L", im.size, 90); ImageDraw.Draw(m).polygon(q, fill=255); pic = Image.composite(im, Image.new("RGB", im.size, (60, 60, 60)), m); d = ImageDraw.Draw(pic); d.line(q + [q[0]], fill=(255, 0, 180), width=2); pic.save(A / "pictures" / f"{n}.jpg", quality=90); print(out[i]["name"], out[i]["edition"], len(full), out[i]["added_percent"], out[i]["removed_percent"])
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))


PAGE = """<!doctype html><html lang=en><meta charset=utf-8><title>Outlines</title><style>body{font:17px system-ui;margin:0;background:#f4f4f0;height:100vh;display:flex;flex-direction:column}header,footer{padding:9px 14px}main{flex:1;min-height:0;overflow:auto;display:flex}img{margin:auto;max-width:100%;max-height:100%}img.z{max-width:none;max-height:none;width:1700px;margin:0}kbd{background:#ddd;padding:1px 7px}</style>
<header><b id=p></b> The bright part is what we show. <b>Does the pink line follow the edge of the map?</b> Click the picture to enlarge.</header><main><img id=i alt="sheet with its outline"></main><footer><kbd>y</kbd> yes &nbsp; <kbd>n</kbd> no, redraw &nbsp; <kbd>&larr;</kbd> back &nbsp; <b id=m role=status></b></footer>
<script>let k=0,L=[];const e=i=>document.getElementById(i);function s(){e('p').textContent=(k+1)+' / '+L.length+'  '+L[k]+'. ';e('i').className='';e('i').src='/img/'+k}
fetch('/n').then(r=>r.json()).then(d=>{L=d.names;k=Math.min(d.done,L.length-1);s();if(d.done>=L.length)e('m').textContent='All done. Tell Claude.'});e('i').onclick=()=>e('i').classList.toggle('z');
onkeydown=async v=>{if(v.repeat||v.metaKey||v.ctrlKey)return;if('yn'.includes(v.key)){const r=await fetch('/a',{method:'POST',body:JSON.stringify({n:k,a:v.key})});if(!r.ok){e('m').textContent='Not saved, press again';return}if(k<L.length-1){k++;s()}else e('m').textContent='All done. Tell Claude.'}else if(v.key=='ArrowLeft'&&k){k--;s()}}</script></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, c, b, t="application/json"): self.send_response(c); self.send_header("Content-Type", t); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        O = json.loads(OUT.read_text()); f = A / "pictures" / f"{self.path[5:]}.jpg"
        if self.path == "/": return self.out(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/n": return self.out(200, json.dumps({"names": [f"{v['name']}, {v['edition']} edition" for v in O.values()], "done": len(json.loads((A / "answers.json").read_text())) if (A / "answers.json").exists() else 0}).encode())
        if self.path.startswith("/img/") and self.path[5:].isdigit() and f.exists(): return self.out(200, f.read_bytes(), "image/jpeg")
        self.out(404, b"")
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); f = A / "answers.json"; a = json.loads(f.read_text()) if f.exists() else {}; ids = list(json.loads(OUT.read_text()))
        if b["a"] not in "yn" or int(b["n"]) not in range(len(ids)): return self.out(400, b"")
        a[ids[int(b["n"])]] = {"answer": b["a"], "at": time.strftime("%FT%T")}; f.write_text(json.dumps(a, indent=1)); self.out(200, b"{}")


if __name__ == "__main__":
    if sys.argv[1] == "build": build()
    else: print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
