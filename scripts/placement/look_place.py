"""Does a sheet lie where its print says? A blind look at 12 sheets (rule: docs/research/look-12.md).

    VMA_MAIN=... PYTHONPATH=work/placement TRAIN_PYTHON scripts/placement/look_place.py draw | page | take

draw   the questions and their pictures, once (VMA_DOWNLOAD=N allows N tile requests)      take   the answers against the rule"""

import json, os, random, subprocess, sys, tempfile, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from vma_place import cut, grid, modules, store
from vma_place.paths import REPO
from vma_place.shape import ORIGIN, SHIFT

RUNS = REPO / "work/placement/runs"; store.ROOT, store.UNDER = RUNS / "recover-62-trial", RUNS / "modules-2026-12-20-a/results"
A = REPO / "work/placement/answers/looks-2026-12-21"; PICS, DRAW, KEY, ANSWERS = A / "pictures", A / "draw.json", A / "key.json", A / "answers.json"
ASKED = "14d25f66 3c3da051 45d39f7a 4860f2ef 495ef497 7f2e5c30 9308ff93 adcbef30 f834ac44 f982ae5a fe09ee69 08d92d98".split()
DEM = REPO.parent / "vietnam-map-archive/work/indochine-100k/dem-glo30/all.vrt"; OSM = Path.home() / "Work/Data/osm"
TRAPS, SEED, PORT, W, H, KEYS = 4, 20261221, 8846, 37.5, 50.0, "01234u"
rd = lambda f: json.loads(Path(f).read_text()); INPUT = REPO / "work/placement/inputs"


def share(f, g):
    """How much of the smaller frame the two have in common."""
    area = lambda a: (a[1] - a[0]) * (a[3] - a[2]); return max(0, min(f[1], g[1]) - max(f[0], g[0])) * max(0, min(f[3], g[3]) - max(f[2], g[2])) / min(area(f), area(g))


def map_box(ed, i):
    """The map without its margin: inside the frame on every side."""
    q = {c: v["px"] for c, v in store.load(ed, "corners", i)["answer"].items()}; d = 40
    x0, x1 = max(q["NW"][0], q["SW"][0]) + d, min(q["NE"][0], q["SE"][0]) - d; y0, y1 = max(q["NW"][1], q["NE"][1]) + d, min(q["SW"][1], q["SE"][1]) - d
    b = [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]
    widths = [int(b[2] / k) for k in (2.1, 4.2)]; return b, min(widths, key=lambda w: sum(not p.exists() for _, p in cut.tile_files(i, b, w)))  # whichever is saved


def missing(ed, i): b, w = map_box(ed, i); return sum(not p.exists() for _, p in cut.tile_files(i, b, w))


def sheet_picture(ed, i):
    b, w = map_box(ed, i); return cut.picture(i, cut.cut(i, {"map": (b, w)})["map"]).convert("RGB").resize((1050, round(1050 * b[3] / b[2])), Image.LANCZOS)


def box(f):
    """A frame (km from the survey's axes) as degrees: west, south, east, north."""
    lon, lat = zip(*[grid.TO_DEGREES.transform((x + ORIGIN[0]) * 1000, (y + ORIGIN[1]) * 1000) for x in f[:2] for y in f[2:]])
    return min(lon) + SHIFT[0] / 111320 / np.cos(np.radians(lat[0])), min(lat) + SHIFT[1] / 110574, max(lon) + SHIFT[0] / 111320 / np.cos(np.radians(lat[0])), max(lat) + SHIFT[1] / 110574


def rivers(F):
    """Today's rivers around these frames: each big file is read once."""
    B = np.array([box(f) for f in F]); around = [*B[:, :2].min(0), *B[:, 2:].max(0)]; out = []
    with tempfile.TemporaryDirectory() as t:
        jobs = [(f"{t}/{k}.json", subprocess.Popen(["ogr2ogr", "-f", "GeoJSON", f"{t}/{k}.json", str(OSM / p), "lines", "-where", "waterway IN ('river','canal')", "-spat", *map(str, around)], stderr=subprocess.DEVNULL))
                for k, p in enumerate(("laos/laos-latest.osm.pbf", "cambodia/cambodia-latest.osm.pbf", "vn/vietnam-latest.osm.pbf"))]
        for f, job in jobs:
            assert job.wait() == 0, f
            for g in rd(f)["features"]: out += [g["geometry"]["coordinates"]] if g["geometry"]["type"] == "LineString" else g["geometry"]["coordinates"]
    return out


def ground_picture(f, lines):
    """Relief and water of today in a frame."""
    x0, y0, x1, y1 = box(f); w, h = 1050, round(1050 * (f[3] - f[2]) / (f[1] - f[0]))
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["gdalwarp", "-q", "-te", *map(str, (x0, y0, x1, y1)), "-ts", str(w), str(h), "-r", "bilinear", "-ot", "Float32", str(DEM), f"{t}/d.tif"], check=True); z = np.asarray(Image.open(f"{t}/d.tif"), float)
    gy, gx = np.gradient(z, 1000 * (f[1] - f[0]) / w); s = np.clip(.75 + (gx - gy) * 1.6, .25, 1); rgb = np.stack([s * 240, s * 235, s * 215], 2); rgb[z <= .01] = (150, 190, 225)
    im = Image.fromarray(rgb.astype(np.uint8)); d = ImageDraw.Draw(im)
    for line in lines: d.line([((x - x0) / (x1 - x0) * w, (y1 - y) / (y1 - y0) * h) for x, y, *_ in line], fill=(40, 90, 190), width=4)
    return im


def draw():
    assert not DRAW.exists(), "the draw is made once"
    cut.tools(); rng = random.Random(SEED); names = rd(INPUT / "sheet-names.json")["names"]; cells = {e: rd(INPUT / f"catalogue-cells-{e}.json")["cells"] for e in ("1st", "2nd")}; placed, all_ = {}, {}
    for e in ("1st", "2nd"):
        for i in modules.sheets(modules.edition(e), None):
            r = store.load(e, "verdict", i); all_[i] = (e, r)
            if not r["declined"]: placed[i] = (e, r["answer"]["frame"])
    asked = [next(i for i in all_ if i.startswith(a)) for a in ASKED]; frame = lambda i: all_[i][1]["answer"]["frame"] or all_[i][1]["answer"]["nearest"]["frame"]
    far = lambda f, g: abs(f[0] + f[1] - g[0] - g[1]) / W + abs(f[2] + f[3] - g[2] - g[3]) / H; key = []

    def question(i, trap):
        e, f = all_[i][0], frame(i); true = sorted((j for j, (k, g) in placed.items() if k != e and j not in asked and share(f, g) >= .35), key=lambda j: (-share(f, placed[j][1]), missing(placed[j][0], j)))
        if not true:  # no sheet there: today's ground
            c = cells[e].get(i); spots = [f] + ([c] if c and share(f, c) < .02 else []) + [[f[0] + x * W, f[1] + x * W, f[2] + y * H, f[3] + y * H] for x, y in rng.sample([(-1.5, 0), (1.5, 0), (0, -1), (0, 1)], 4)]
            return {"sheet": i, "list": e, "trap": False, "claim": f, "options": [{"ground": g, "right": n == 0} for n, g in enumerate(spots[:4])]}
        near = sorted((j for j, (k, g) in placed.items() if k != e and j not in asked and share(f, g) < .02), key=lambda j: (far(f, placed[j][1]) + rng.random(), j)); c, wrong = cells[e].get(i), []
        if c and share(f, c) < .02: near = sorted((j for j in near if share(c, placed[j][1]) > .5), key=lambda j: -share(c, placed[j][1]))[:1] + near
        for j in near:
            if len(wrong) < 3 + trap and j not in wrong and not missing(placed[j][0], j) and all(share(placed[j][1], placed[k][1]) < .02 for k in wrong): wrong.append(j)
        return {"sheet": i, "list": e, "trap": trap, "claim": f, "options": [{"sheet": j, "right": j in true[:1]} for j in [*([] if trap else true[:1]), *wrong]]}

    pool = [i for i, (e, f) in placed.items() if e == "1st" and i not in asked and not missing(e, i) and any(k == "2nd" and share(f, g) > .9 for k, g in placed.values())]
    key = [question(i, False) for i in asked] + [question(i, True) for i in rng.sample(sorted(pool), TRAPS)]; rng.shuffle(key)
    need = {(k["list"], k["sheet"]) for k in key} | {(placed[o["sheet"]][0], o["sheet"]) for k in key for o in k["options"] if "sheet" in o}; tiles = sum(missing(*n) for n in need); print(len(need), "sheet pictures,", tiles, "tiles not saved")
    if tiles > cut.left: sys.exit(f"to fetch them: VMA_DOWNLOAD={tiles}")
    PICS.mkdir(parents=True, exist_ok=True)
    for n, k in enumerate(key):
        rng.shuffle(k["options"]); assert len(k["options"]) == 4, k; k["n"] = n; k["name"] = names[k["sheet"]]
        sheet_picture(k["list"], k["sheet"]).save(PICS / f"{n}-0.jpg", quality=88)
        water = rivers([o["ground"] for o in k["options"]]) if "ground" in k["options"][0] else None
        for m, o in enumerate(k["options"], 1): (ground_picture(o["ground"], water) if "ground" in o else sheet_picture(placed[o["sheet"]][0], o["sheet"])).save(PICS / f"{n}-{m}.jpg", quality=88); o["name"] = names.get(o.get("sheet"))
    KEY.write_text(json.dumps(key, indent=1, ensure_ascii=False)); DRAW.write_text(json.dumps({"questions": len(key)})); print(len(key), "questions")


PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Same ground?</title><style>
body{font:16px system-ui;margin:0;background:#f4f4f0;color:#111;height:100vh;display:flex;flex-direction:column}
header,footer{padding:8px 16px;display:flex;gap:18px;flex-wrap:wrap;align-items:center}main{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1.5fr;gap:12px;padding:0 16px}
#opts{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;min-height:0}figure{margin:0;min-height:0;min-width:0;display:flex;flex-direction:column}img{flex:1;min-height:0;width:100%;object-fit:contain;object-position:top;cursor:zoom-in}
figcaption{font-weight:700;padding:2px 0}kbd{font:14px ui-monospace,monospace;background:#ddd;padding:1px 7px;border-radius:3px}#big{position:fixed;inset:0;background:#222;overflow:auto;display:none;cursor:zoom-out}#big img{width:auto;max-width:none;display:block;margin:auto;cursor:zoom-out}
@media(min-width:1200px){#opts{grid-template-columns:repeat(4,1fr)}}</style></head><body>
<header><b id="pos"></b><span>Which map on the right shows <b>the same ground</b> as the map on the left, at least in part?</span><span id="msg" style="color:#a00"></span></header>
<main><figure><figcaption>This sheet</figcaption><img id="q" alt="the sheet"></figure><div id="opts"></div></main>
<footer><span><kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> <kbd>4</kbd> that one</span><span><kbd>0</kbd> none of them</span><span><kbd>u</kbd> can't tell</span><span><kbd>←</kbd> back</span><span>Click a map to enlarge it, again to close. Look at rivers, coast, towns, names.</span></footer><div id="big"><img alt="enlarged"></div>
<script>
let S=[],k=0,t0=0,busy=false;const $=i=>document.getElementById(i),big=$('big');
const pic=(n,m)=>'/img/'+n+'-'+m;
for(let m=1;m<5;m++)$('opts').insertAdjacentHTML('beforeend','<figure><figcaption>'+m+'</figcaption><img id="o'+m+'" alt="map '+m+'"></figure>');
document.querySelectorAll('main img').forEach(i=>i.onclick=()=>{big.firstChild.src=i.src;big.style.display='block';big.scrollTo(0,0)});big.onclick=()=>big.style.display='none';
function show(){big.style.display='none';$('pos').textContent=(k+1)+' / '+S.length;$('q').src=pic(k,0);for(let m=1;m<5;m++)$('o'+m).src=pic(k,m);
$('msg').textContent=S.every(x=>x!==null)?'All done. Tell Claude you are done.':S[k]!==null?'answered: '+S[k]:'';t0=performance.now()}
async function save(a){if(busy)return;busy=true;try{const r=await fetch('/answer',{method:'POST',body:JSON.stringify({n:k,answer:a,secs:(performance.now()-t0)/1000})});if(!r.ok)throw 0;S[k]=a;if(k<S.length-1)k++;show()}catch(e){$('msg').textContent='Not saved. Press the key again.'}busy=false}
document.addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.repeat)return;if('01234u'.includes(e.key))save(e.key);else if(e.key=='Escape')big.style.display='none';else if(e.key=='ArrowLeft'&&k>0){k--;show()}else if(e.key=='ArrowRight'&&k<S.length-1){k++;show()}});
fetch('/state').then(r=>r.json()).then(s=>{S=s;k=Math.max(0,S.indexOf(null));show()});
</script></body></html>"""


class Page(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, code, body, kind="application/json"):
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if self.path == "/": return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state": a = rd(ANSWERS) if ANSWERS.exists() else {}; return self.send(200, json.dumps([(a.get(str(n)) or {}).get("answer") for n in range(rd(DRAW)["questions"])]).encode())
        name = self.path.removeprefix("/img/"); f = PICS / f"{name}.jpg"
        if name.replace("-", "").isdigit() and f.exists(): return self.send(200, f.read_bytes(), "image/jpeg")
        self.send(404, b"")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if b["answer"] not in list(KEYS) or int(b["n"]) not in range(rd(DRAW)["questions"]): return self.send(400, b"")
        a = rd(ANSWERS) if ANSWERS.exists() else {}; old = a.get(str(int(b["n"])))  # a changed answer keeps the first
        a[str(int(b["n"]))] = {"answer": b["answer"], "secs": round(float(b["secs"]), 1), "at": time.strftime("%Y-%m-%dT%H:%M:%S"), **({"before": old} if old else {})}
        t = ANSWERS.with_suffix(".tmp"); t.write_text(json.dumps(a, indent=1)); os.replace(t, ANSWERS); self.send(200, b"{}")


def take():
    a, K = rd(ANSWERS), rd(KEY); assert len(a) == len(K), f"{len(K) - len(a)} not answered"; bad, out = 0, []
    for k in K:
        v = a[str(k["n"])]["answer"]; o = k["options"][int(v) - 1] if v in "1234" else None; bad += k["trap"] and o is not None
        out.append((k["name"], k["sheet"][:8], "TRAP" if k["trap"] else "asked", "the claimed place" if o and o["right"] else f"another place: {o['name'] or o.get('ground')}" if o else "none of them" if v == "0" else "cannot tell", a[str(k["n"])]["secs"]))
    for r in sorted(out, key=lambda r: r[2]): print(*r, sep=" | ")
    print("traps matched to a picture:", bad, "of", TRAPS, "->", ["the sitting counts", "ask again with new traps"][bad] if bad < 2 else "the answers are not used")


if __name__ == "__main__":
    if sys.argv[1] == "page": print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), Page).serve_forever()
    else: {"draw": draw, "take": take}[sys.argv[1]]()
