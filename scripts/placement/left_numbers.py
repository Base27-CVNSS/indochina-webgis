"""Sitting 1 on the 25 sheets left: the printed km at the corners (rule: docs/research/left-25-help.md). Saved tiles only.

    VMA_MAIN=... PYTHONPATH=work/placement TRAIN_PYTHON scripts/placement/left_numbers.py draw | page | score"""

import json, os, random, re, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from vma_place import cut, store
from vma_place.paths import REPO

RUNS = REPO / "work/placement/runs"; A = REPO / "work/placement/answers/left-25-numbers"; KEY, ANS, PICS = A / "key.json", A / "answers.json", A / "crops"
store.ROOT, store.UNDER = RUNS / "modules-2026-12-21-a/helped", RUNS / "modules-2026-12-21-a/results"      # a clicked corner where there is one
rd = lambda p: json.loads(Path(p).read_text()); NAME = rd(REPO / "work/placement/inputs/sheet-names.json")["names"]
ASK = {  # (name, edition): corners
    **{(n, "1st"): "NW NE SE SW" for n in ("Thakhek", "Phan - Rang (E)", "Stung - Treng (W)", "Phan -Thiet (E)", "Ban Sot (E)")},  # D
    **{(n, "1st"): "NW NE SE SW" for n in ("Quang Ngai", "Kompong Thom (W)", "Vang - Vieng (W)")}, ("Vang Vieng (W)", "2nd"): "NW NE SE SW",  # B
    ("Tchépone (W)", "1st"): "NW SE SW", ("Hanoi (W)", "1st"): "NW NE SW", ("Haut - Donnaï", "1st"): "NW NE SW",  # C: the corner not found is left out
}
GROUP = lambda n: "D" if n in ("Thakhek", "Phan - Rang (E)", "Stung - Treng (W)", "Phan -Thiet (E)", "Ban Sot (E)") else "C" if n in ("Tchépone (W)", "Hanoi (W)", "Haut - Donnaï") else "B"


def sheet(name, ed):
    return next(i for i, n in NAME.items() if n == name and (store.UNDER / ed / "type" / f"{i}.json").exists())


def draw():
    assert not KEY.exists(), "the draw is made once"
    cut.tools(); PICS.mkdir(parents=True); rng = random.Random(20261230); win = []
    for (n, ed), cs in ASK.items():
        i = sheet(n, ed)
        for c in cs.split(): win.append({"sheet": i, "name": n, "edition": ed, "corner": c, "group": GROUP(n), "known": None})
    tsv = [l.split("\t") for l in (RUNS / "modules-2026-12-21-b/sheets.tsv").read_text().splitlines()[1:]]
    pool = sorted(r[0] for r in tsv if r[1] == "1st" and r[2] == "double" and r[4] == "placed")
    both = []
    for i in pool:
        b = store.load("1st", "box_numbers", i)["answer"] or []
        for c in ("NW", "NE", "SE", "SW"):
            v = {x["level"]: x["km"] for x in b if x["corner"] == c and x["km"] is not None}
            if len(v) == 2: both.append((i, c, v[True], v[False]))
    for i, c, up, side in rng.sample(both, 6): win.append({"sheet": i, "name": NAME[i], "edition": "1st", "corner": c, "group": "ordinary", "known": [up, side]})
    rng.shuffle(win)
    for k, w in enumerate(win):
        w["i"] = k; cut.picture(w["sheet"], store.load(w["edition"], "cut", w["sheet"])["answer"]["cuts"][f"window_{w['corner']}"]).convert("RGB").save(PICS / f"{k}.png")
    KEY.write_text(json.dumps(win, indent=1, ensure_ascii=False)); print(len(win), "windows,", sum(w["known"] is None for w in win), "asked")


PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Corner numbers</title><style>
body{font:16px system-ui;margin:12px;background:#f4f4f0;color:#111}.bar{margin:6px 0;display:flex;gap:16px;flex-wrap:wrap;align-items:center}
#img{display:block;width:860px;height:860px;border:1px solid #999}kbd{font:13px ui-monospace,monospace;background:#ddd;padding:1px 6px;border-radius:3px}
#c{font-size:22px;font-weight:bold}input{font:20px ui-monospace,monospace;width:180px;padding:4px}#msg{color:#a00}</style></head><body>
<div class="bar"><b id="pos"></b><span id="c"></span><span id="done"></span><span id="msg" role="status"></span></div>
<div class="bar"><label>Upright <input id="u" autocomplete="off"></label><label>Sideways <input id="s" autocomplete="off"></label>
<span><kbd>Tab</kbd> next box</span><span><kbd>Enter</kbd> save (empty = none)</span><span><kbd>↑</kbd><kbd>↓</kbd> move</span></div>
<img id="img" alt="a corner of the sheet's margin">
<div class="bar"><span>The <b>km numbers printed at this corner</b> (the frame's coordinates, often with a K): the one <b>written upright</b>, and the one <b>written sideways</b> (turned 90°). Type them as printed, e.g. <code>654K,500</code>.</span></div>
<script>
let S=[],k=0,t0=0;const $=i=>document.getElementById(i);
async function load(){S=await (await fetch('/state')).json();k=S.findIndex(o=>o.up===null);if(k<0)k=0;show();}
function show(){const o=S[k];$('img').src='/img/'+o.i;$('pos').textContent=(k+1)+' / '+S.length;$('c').textContent=o.corner+' corner';
$('done').textContent=S.filter(o=>o.up!==null).length+' answered';$('u').value=o.up||'';$('s').value=o.side||'';$('u').focus();
$('msg').textContent=S.every(o=>o.up!==null)?'All done. Tell Claude you are done.':(o.up!==null?'saved':'');t0=performance.now();}
async function save(){const o=S[k],up=$('u').value.trim(),side=$('s').value.trim();
const r=await fetch('/answer',{method:'POST',body:JSON.stringify({i:o.i,up,side,secs:(performance.now()-t0)/1000})});if(!r.ok){$('msg').textContent='Not saved. Press Enter again.';return}
o.up=up;o.side=side;if(k<S.length-1)k++;show();}
document.addEventListener('keydown',e=>{if(e.key=='Enter'){e.preventDefault();save();}else if(e.key=='ArrowDown'&&k<S.length-1){e.preventDefault();k++;show();}else if(e.key=='ArrowUp'&&k>0){e.preventDefault();k--;show();}});
load();</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, code, body, ctype="application/json"):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        a = rd(ANS) if ANS.exists() else {}
        if self.path == "/": return self.send(200, PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/state":   # index, corner name and the answer so far: nothing else
            return self.send(200, json.dumps([{"i": w["i"], "corner": w["corner"], "up": (a.get(str(w["i"])) or {}).get("up"), "side": (a.get(str(w["i"])) or {}).get("side")} for w in rd(KEY)]).encode())
        if self.path.startswith("/img/"): return self.send(200, (PICS / f"{int(self.path[5:])}.png").read_bytes(), "image/png")
        self.send(404, b"")

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); a = rd(ANS) if ANS.exists() else {}
        a[str(int(b["i"]))] = {"up": str(b["up"])[:40], "side": str(b["side"])[:40], "secs": round(float(b["secs"]), 1), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        t = ANS.with_suffix(".tmp"); t.write_text(json.dumps(a, indent=1, ensure_ascii=False)); os.replace(t, ANS); self.send(200, b"{}")


def km(text: str) -> float | None:
    """'654K,500' -> 654.5; '' -> None"""
    w = re.sub(r"[kK]\s*[,.]?", ".", text.replace(" ", "")).replace(",", ".").strip(".")
    try: return float(w) if w else None
    except ValueError: return None


def place_d():
    """Group D: the typed numbers take the place of the reader's, and the judge runs again on those sheets alone, into
    RUN a/helped-left (today's code and settings, those of run b). Clicked corners of 20 Dec come along."""
    import shutil, subprocess
    from vma_place import modules
    a, k = rd(ANS), rd(KEY); base = RUNS / "modules-2026-12-21-a"; root = base / "helped-left"; assert not root.exists(), "made once"
    os.environ.update(VMA_RESULTS=str(root), VMA_RESULTS_UNDER=str(base / "results"), VMA_TYPES=str(RUNS / "modules-2026-12-21-b/types.json"))
    store.ROOT, store.UNDER = root, base / "results"; E = modules.edition("1st"); ids = sorted({w["sheet"] for w in k if w["group"] == "D"})
    for i in ids:
        if (c := base / "helped/1st/corners" / f"{i}.json").exists(): (root / "1st/corners").mkdir(parents=True, exist_ok=True); shutil.copy(c, root / "1st/corners")
        nums = [{"corner": w["corner"], "level": lv, "km": km(a[str(w["i"])]["up" if lv else "side"]), "reads": [["typed by Tuệ", 1.0]]} for w in k if w["sheet"] == i for lv in (True, False)]
        store.save(store.Sheet("1st", i, "box_numbers", E["modules"]), nums, None, [str(ANS)], set(), 0)
    sys.exit(subprocess.call([sys.executable, "-m", "vma_place.cli", "run", "verdict", "--edition", "1st", "--sheets", ",".join(ids)]))


def place_bc():
    """Groups B and C: each corner by its own typed km, signs and order from the sheet's nearest claim; affine fit through
    the corners. Writes A/corner-fits.json."""
    import math
    import numpy as np
    a, k = rd(ANS), rd(KEY); store.ROOT, store.UNDER = RUNS / "modules-2026-12-21-a/helped", RUNS / "modules-2026-12-21-a/results"; B = RUNS / "modules-2026-12-21-b/results"; out = {}
    for i in sorted({w["sheet"] for w in k if w["group"] in ("B", "C")}):
        W_ = [w for w in k if w["sheet"] == i]; ed = W_[0]["edition"]; v = rd(B / ed / "verdict" / f"{i}.json")["answer"] or {}
        f = v.get("frame") or (v.get("nearest") or {}).get("frame") if isinstance(v.get("nearest"), dict) else v.get("frame") or v.get("nearest")
        q = {c: x["px"] for c, x in store.load(ed, "corners", i)["answer"].items()}
        typed = {w["corner"]: (km(a[str(w["i"])]["up"]), km(a[str(w["i"])]["side"])) for w in W_}
        typed = {c: t for c, t in typed.items() if None not in t and q.get(c)}
        if not f or len(typed) < 3: out[i] = {"name": W_[0]["name"], "placed": False, "why": f"{len(typed)} corners with both numbers" + ("" if f else "; no claim")}; continue
        best = None
        for swap in (False, True):           # which typed number is east, which north; signs from the claim
            pts = {c: ((t[1], t[0]) if swap else t) for c, t in typed.items()}
            pts = {c: (math.copysign(x, f[0] + f[1]), math.copysign(y, f[2] + f[3])) for c, (x, y) in pts.items()}
            miss = sum(min(abs(x - f[0]), abs(x - f[1])) + min(abs(y - f[2]), abs(y - f[3])) for x, y in pts.values())
            if best is None or miss < best[0]: best = (miss, pts)
        pts = best[1]; P = np.array([[*q[c], 1] for c in pts], float); K = np.array([pts[c] for c in pts], float) * 1000
        fit = np.linalg.lstsq(P, K, rcond=None)[0]; res = np.hypot(*(P @ fit - K).T); worst = float(res.max())
        ok = len(pts) == 3 or worst <= 100
        out[i] = {"name": W_[0]["name"], "edition": ed, "claim": f, "corners_km": pts, "corners_px": {c: q[c] for c in pts}, "worst_m": round(worst, 1), "corners": len(pts), "placed": ok,
                  "why": "3 corners: exact, no check" if len(pts) == 3 else f"largest corner miss {worst:.0f} m" + ("" if ok else " > 100 m")}
        print(W_[0]["name"], out[i]["why"], pts)
    for i, o in out.items():
        if "corners_km" not in o: print(o["name"], o["why"])
    (A / "corner-fits.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "page": print("http://127.0.0.1:8850", flush=True); ThreadingHTTPServer(("127.0.0.1", 8850), H).serve_forever()
    else: {"draw": draw, "place_d": place_d, "place_bc": place_bc}[sys.argv[1]]()


