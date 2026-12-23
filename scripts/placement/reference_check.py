"""Blind check of the reference on the full run's misses (rule: docs/research/reference-check-2026-12-21.md). Saved tiles only.

    VMA_MAIN=... PYTHONPATH=work/placement:work/placement/score:scripts/indochine100k TRAIN_PYTHON scripts/placement/reference_check.py draw | corners | numbers | score

draw     the windows, once          corners  the corner page (port 8848)
numbers  the number page (8849)     score    against the rule, once; writes the fixes file"""

import json, math, os, random, re, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np
import corner_clicks_561 as C
from vma_place import cut, store
from vma_place.paths import REPO

RUN = REPO / "work/placement/runs/modules-2026-12-21-a"; A = REPO / "work/placement/answers/reference-check-2026-12-21"
CD, ND = A / "corners", A / "numbers"; KEY = A / "key.json"; S, JIT = 480, 60
C.DRAW, C.ANSWERS, C.CROPS = CD / "draw.json", CD / "clicks.json", CD / "crops"
OLD = "Click the corner of the <b>thin inner frame line</b> (the line the tick marks stand on), not the thick outer border."
assert C.PAGE.count(OLD) == 1 and C.PAGE.count("show();}\ndocument") == 1
C.PAGE = C.PAGE.replace(OLD, "Click the corner of <b>the map's own frame</b>, where the map picture ends. Other lines may cross near it.").replace(
    "show();}\ndocument", "show();if(S.every(o=>o.status))$('msg').textContent='All done. Tell Claude you are done.';}\ndocument")
rd = lambda p: json.loads(Path(p).read_text()); store.ROOT, store.UNDER = RUN / "results", None
NAME = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]; ID = {n: i for i, n in NAME.items()}
ROWS = {l.split("\t")[0]: l.split("\t") for l in (RUN / "sheets.tsv").read_text().splitlines()[1:]}
MISS = ["Phan - Rang (W)", "Phat-Diêm (E)", "Phu - Gia", "Thanh -Hoa (W)", "Pak-Hin-Boun (E)"]
DOUBT_C = [("Phat-Diêm (E)", "NW"), ("Phat-Diêm (E)", "SW"), ("Thanh -Hoa (W)", "NE")]
DOUBT_N = [("Phan - Rang (W)", "SW"), ("Phu - Gia", "NW"), ("Phu - Gia", "SW")]


def reference():
    """{sheet: (reference corners px, reference frame km)} for the 1st list, as score/full_run.py"""
    from old_runner import route_325 as R
    P = REPO / "work/placement/runs/indochine-100k/2026-12-16-corpus-o/indochine-100k-1st/routing.json"; A_ = R.sheets(); FIX = rd(REPO / "work/placement/inputs/reference-corner-fixes.json")["sheets"]; out = {}
    for v in rd(P)["rows"].values():
        i = v["sheet"]; km = (v.get("frame") or {}).get("km"); at = {c: a["new"] for c, a in A_[i]["audit"].items() if a.get("ok") and a.get("new")} | {c: a["click"] for c, a in FIX.get(i, {}).items()}
        if km and len(at) >= 2: out[i] = (at, km)
    return out


def draw():
    assert not KEY.exists(), "the draw is made once"
    REF = reference(); cut.tools(); CD.mkdir(parents=True); ND.mkdir(parents=True); (CD / "crops").mkdir(); (ND / "crops").mkdir()
    pool = sorted(i for i, r in ROWS.items() if r[1] == "1st" and r[2] == "double" and r[4] == "placed" and NAME.get(i) not in MISS and i in REF)
    q = lambda i: {c: v["px"] for c, v in store.load("1st", "corners", i)["answer"].items()}; fr = lambda i: store.load("1st", "verdict", i)["answer"]["frame"]
    agree = [i for i in pool if len(REF[i][0]) == 4 and all(math.dist(q(i)[c], REF[i][0][c]) <= 3 for c in REF[i][0])]
    rng = random.Random(20261228); win = [(ID[n], c, True) for n, c in DOUBT_C] + [(i, rng.choice(["NW", "NE", "SE", "SW"]), False) for i in rng.sample(agree, 9)]; rng.shuffle(win)
    key = {"corners": [], "numbers": []}; out = []
    for n, (i, c, doubt) in enumerate(win):
        w = store.load("1st", "cut", i)["answer"]["cuts"][f"window_{c}"]; X, Y, ww, hh = w["box"]; a, b = q(i)[c], REF[i][0][c]; m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
        x, y = int(m[0]) - S // 2 + rng.randint(-JIT, JIT), int(m[1]) - S // 2 + rng.randint(-JIT, JIT); x, y = min(max(x, X), X + ww - S), min(max(y, Y), Y + hh - S)
        cut.picture(i, w).convert("RGB").crop((x - X, y - Y, x - X + S, y - Y + S)).save(CD / "crops" / f"{n}.png")
        out.append({"i": n, "corner": c}); key["corners"].append({"i": n, "sheet": i, "name": NAME[i], "corner": c, "x0": x, "y0": y, "run": a, "reference": b, "doubt": doubt})
    C.DRAW.write_text(json.dumps({"windows": out}, indent=1))
    same = [i for i in pool if [round(v, 1) for v in fr(i)] == [round(v, 1) for v in REF[i][1]]]
    num = lambda i: [(b["corner"], b["km"]) for b in store.load("1st", "box_numbers", i)["answer"] if b["km"] is not None]
    rng = random.Random(20261229); ok = [i for i in same if num(i)]; win = [(ID[n], c, None) for n, c in DOUBT_N]
    for i in rng.sample(ok, 9): c, k = rng.choice(num(i)); win.append((i, c, k))
    rng.shuffle(win)
    for n, (i, c, k) in enumerate(win):
        cut.picture(i, store.load("1st", "cut", i)["answer"]["cuts"][f"window_{c}"]).convert("RGB").save(ND / "crops" / f"{n}.png")
        key["numbers"].append({"i": n, "sheet": i, "name": NAME[i], "corner": c, "known": k, "doubt": k is None, "run": fr(i), "reference": REF[i][1]})
    KEY.write_text(json.dumps(key, indent=1, ensure_ascii=False)); print(len(key["corners"]), "corner windows,", len(key["numbers"]), "number windows")


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Numbers</title><style>
body{font:16px system-ui;margin:16px;background:#f4f4f0;color:#111}#bar{margin:8px 0;display:flex;gap:16px;flex-wrap:wrap;align-items:center}
#img{display:block;width:900px;height:900px;border:1px solid #999}.k{font:13px ui-monospace,monospace;background:#ddd;padding:1px 5px;border-radius:3px}
#c{font-size:22px;font-weight:bold}#t{font:20px ui-monospace,monospace;width:360px;padding:4px}</style></head><body>
<div id="bar"><b id="pos"></b><span id="c"></span><span id="done"></span><span id="prev"></span><span id="msg" style="color:#a00"></span></div>
<div id="bar"><input id="t" autocomplete="off" placeholder="numbers as printed, e.g. 654K,500  300"><span><span class="k">Enter</span> save (empty = no km number)</span><span><span class="k">↑</span><span class="k">↓</span> move</span></div>
<img id="img">
<div id="bar"><span>Type <b>every km number printed in this window</b> (the boxed coordinates of the frame), as printed, with a space between them. Leave it empty if there is none.</span></div>
<script>
let S=[],k=0,t0=0;const $=id=>document.getElementById(id);
async function load(){S=await (await fetch('/state')).json();k=S.findIndex(o=>o.text===null);if(k<0)k=0;show();}
function show(){const o=S[k];$('img').src='/img/'+o.i;$('pos').textContent=(k+1)+' / '+S.length;$('c').textContent=o.corner+' corner';
$('done').textContent=S.filter(o=>o.text!==null).length+' answered';$('prev').textContent=o.text!==null?'saved':'';$('t').value=o.text||'';$('t').focus();
$('msg').textContent=S.every(o=>o.text!==null)?'All done. Tell Claude you are done.':'';t0=performance.now();}
async function save(){const o=S[k],text=$('t').value.trim();await fetch('/answer',{method:'POST',body:JSON.stringify({i:o.i,text,secs:(performance.now()-t0)/1000})});
o.text=text;if(k<S.length-1)k++;show();}
document.addEventListener('keydown',e=>{if(e.key=='Enter'){e.preventDefault();save();}else if(e.key=='ArrowDown'&&k<S.length-1){k++;show();}else if(e.key=='ArrowUp'&&k>0){k--;show();}});
load();</script></body></html>"""
NA = ND / "answers.json"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        ans = rd(NA) if NA.exists() else {}
        if self.path == "/": return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state":   # index, corner name and the answer so far: nothing else
            return self.send(200, json.dumps([{"i": k["i"], "corner": k["corner"], "text": (ans.get(str(k["i"])) or {}).get("text")} for k in rd(KEY)["numbers"]]).encode(), "application/json")
        if self.path.startswith("/img/"): return self.send(200, (ND / "crops" / f"{int(self.path[5:])}.png").read_bytes(), "image/png")
        self.send(404, b"", "text/plain")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); ans = rd(NA) if NA.exists() else {}
        ans[str(int(b["i"]))] = {"text": str(b["text"])[:200], "secs": round(float(b["secs"]), 1), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        t = NA.with_suffix(".tmp"); t.write_text(json.dumps(ans, indent=1, ensure_ascii=False)); os.replace(t, NA); self.send(200, b"{}", "application/json")


def values(text: str) -> list[float]:
    """'654K,500 300' -> [654.5, 300.0]"""
    out = []
    for w in text.replace(";", " ").split():
        w = re.sub(r"[kK]\s*[,.]?", ".", w).replace(",", ".").strip(".")
        try: out.append(float(w))
        except ValueError: pass
    return out


def score():
    out = A / "score.json"; assert not out.exists(), "scored once"
    K = rd(KEY); ca = rd(C.ANSWERS); na = rd(NA); assert len(ca) == len(K["corners"]) and len(na) == len(K["numbers"]), "not all answered"
    res = {"corners": [], "numbers": [], "fixes": {}}
    for k in K["corners"]:
        v = ca[str(k["i"])]; p = [k["x0"] + v["x"], k["y0"] + v["y"]] if v["status"] == "click" else None
        d = (round(math.dist(p, k["run"]), 1), round(math.dist(p, k["reference"]), 1)) if p else (None, None)
        res["corners"].append({**{x: k[x] for x in ("name", "corner", "doubt")}, "click": p, "to_run": d[0], "to_reference": d[1], "secs": v["secs"]})
    ordc = [r for r in res["corners"] if not r["doubt"]]; res["corner_page_counts"] = sum(r["to_run"] is not None and r["to_run"] <= 12 for r in ordc) >= 8
    for k in K["numbers"]:
        t = na[str(k["i"])]["text"]; res["numbers"].append({**{x: k[x] for x in ("name", "corner", "doubt", "known")}, "text": t, "values": values(t), "secs": na[str(k["i"])]["secs"]})
    ordn = [r for r in res["numbers"] if not r["doubt"]]; res["number_page_counts"] = sum(any(abs(abs(x) - abs(r["known"])) <= 0.05 for x in r["values"]) for r in ordn) >= 8
    if res["corner_page_counts"]:
        for r, k in zip(res["corners"], K["corners"]):
            if r["doubt"] and r["to_run"] is not None and r["to_run"] <= 12 and r["to_reference"] > 12: res["fixes"].setdefault(k["sheet"], {})[r["corner"]] = {"click": r["click"], "was": k["reference"]}
    if res["number_page_counts"]:
        got = lambda n: [x for r in res["numbers"] if r["doubt"] and r["name"] == n for x in r["values"]]
        if any(abs(x - 654.5) <= 0.05 for x in got("Phan - Rang (W)")) and not any(abs(x - 650) <= 0.05 for x in got("Phan - Rang (W)")):
            k = next(k for k in K["numbers"] if k["name"] == "Phan - Rang (W)"); f = list(k["reference"]); f[2] = -654.5; res["fixes"].setdefault(k["sheet"], {})["frame_km"] = {"read": f, "was": k["reference"]}
        if any(abs(x - 225.2) <= 0.05 for x in got("Phu - Gia")):
            k = next(k for k in K["numbers"] if k["name"] == "Phu - Gia"); f = list(k["reference"]); f[0] = 225.2; res["fixes"].setdefault(k["sheet"], {})["frame_km"] = {"read": f, "was": k["reference"]}
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    (REPO / "work/placement/inputs/reference-fixes-2026-12-21.json").write_text(json.dumps({"about": "Reference (2026-12-16-corpus-o) corners and frames put right by Tuệ's blind check of 21 Dec, after the full run's score (docs/research/reference-check-2026-12-21.md). On top of reference-corner-fixes.json. For scoring only: no module may read it.", "sheets": res["fixes"]}, indent=1, ensure_ascii=False))
    print(json.dumps({x: res[x] for x in ("corner_page_counts", "number_page_counts")})); [print(r) for r in res["corners"] + res["numbers"]]; print("fixes:", json.dumps(res["fixes"], ensure_ascii=False))


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "corners": print("http://127.0.0.1:8848", flush=True); ThreadingHTTPServer(("127.0.0.1", 8848), C.H).serve_forever()
    elif a == "numbers": print("http://127.0.0.1:8849", flush=True); ThreadingHTTPServer(("127.0.0.1", 8849), H).serve_forever()
    else: {"draw": draw, "score": score}[a]()
