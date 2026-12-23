"""Region crops vs tiles on the 30 second-edition test sheets (rule: docs/research/region-crops.md).
python3 scripts/indochine100k/region_crops_test.py fetch | read | score"""
import hashlib, json, sys, time
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, "scripts/indochine100k"); sys.path.insert(0, "work/placement")
import cell_from_print_both as B, cell_from_print_561 as X

O = B.W / "region-crops-test"; RAW = O / "raw"; B.O = O
BASE = "https://iiif.maparchive.vn/iiif/"; UA = {"User-Agent": "vma-placement-test"}
C = X.corners(); IDS = X.J(X.O / "draw.json")["sets"]["test"]
LIM_SIDE, LIM_AREA = 4000, 2_000_000

def parts(b):
    w, h = b[2] - b[0], b[3] - b[1]; long = max(w, h); n = 1
    while long / n > LIM_SIDE or w * h / n > LIM_AREA: n += 1
    step = -(-long // n)
    return [(b[0] + i * step, b[1], min(b[2], b[0] + (i + 1) * step), b[3]) if w >= h else (b[0], b[1] + i * step, b[2], min(b[3], b[1] + (i + 1) * step)) for i in range(n)]

def get(url, path, log):
    import requests; t = time.time(); r = requests.get(url, headers=UA, timeout=60)
    log.append(dict(url=url[len(BASE):], status=r.status_code, bytes=len(r.content), s=round(time.time() - t, 3), cf=r.headers.get("cf-cache-status")))
    if r.ok: path.write_bytes(r.content)
    return r.ok

def fetch():
    RAW.mkdir(parents=True, exist_ok=True); (O / "strips").mkdir(exist_ok=True); log = []
    (O / "draw.json").write_text(json.dumps({"sets": {"test": IDS}}))
    for s in IDS:
        for a, b in X.strips(s, C).items():
            im = Image.new("RGB", (b[2] - b[0], b[3] - b[1]), "white")
            for q in parts(b):
                f = RAW / f"{s}_{q[0]}_{q[1]}_{q[2]}_{q[3]}.jpg"
                if f.exists() or get(f"{BASE}{s}/{q[0]},{q[1]},{q[2] - q[0]},{q[3] - q[1]}/max/0/default.jpg", f, log):
                    im.paste(Image.open(f).convert("RGB"), (q[0] - b[0], q[1] - b[1]))
            im.save(O / "strips" / f"{s}_test_{a}.png")
        f = RAW / f"{s}_small.jpg"
        if not f.exists(): get(f"{BASE}{s}/full/1024,/0/default.jpg", f, log)
    old = json.loads((O / "log.json").read_text()) if (O / "log.json").exists() else []
    (O / "log.json").write_text(json.dumps(old + log, indent=1)); print("requests", len(log))

def read(): B.read("test"); B.ocr("test")

def tiles_strip(s, a, b):
    from vma_place import tiles as TL
    u = TL.plan([(BASE + s, b[0], b[1], b[2] - b[0], b[3] - b[1], b[2] - b[0], "default")], crop_cache=False)["tile_urls"]
    im = Image.new("RGB", (b[2] - b[0], b[3] - b[1]), "white"); n = by = 0
    for url in u:
        p = B.CACHE / f"l0_{hashlib.md5(url.encode()).hexdigest()}.jpg"
        if not p.exists(): continue
        x, y, w, h = map(int, url.split("/")[-4].split(",")); t = Image.open(p).convert("RGB"); n += 1; by += p.stat().st_size
        im.paste(t if t.size == (w, h) else t.resize((w, h)), (x - b[0], y - b[1]))
    return im, len(u), n, by

def score():
    R, K = B.J(O / "reads-test.json"), B.J(O / "ocr-test.json"); T = {r["sheet"]: r for r in X.J(X.O / "score-test.json")}
    RT = X.J(X.O / "reads-test.json"); same = diff = 0; rows = []; tile_req = tile_bytes = 0; px = []
    for s in IDS:
        v = [tuple(float(x) for x in c) for c in X.vote(C[s], R.get(s, {}), K.get(s, {}))]
        good = [c for c in v if c[1] >= 2 and c[2] >= 2]; a = good[0] if good and all(good[0][0] - c[0] >= 2 for c in v if c != good[0]) else None
        ans = a and list(a[3:]); ok = ans == T[s]["answer"]; same += ok; diff += not ok
        lab_r = {ax: sorted(round(r["value"], 1) for r in R.get(s, {}).get(ax, [])) for ax in ("longitude", "latitude")}
        lab_t = {ax: sorted(round(r["value"], 1) for r in RT.get(s, {}).get(ax, [])) for ax in ("longitude", "latitude")}
        for a_, b in X.strips(s, C).items():
            im, nu, nh, by = tiles_strip(s, a_, b); tile_req += nu; tile_bytes += by
            r = np.asarray(Image.open(O / "strips" / f"{s}_test_{a_}.png").convert("L"), float); t = np.asarray(im.convert("L"), float)
            px.append(float(np.abs(r - t).mean()))
        rows.append(dict(sheet=s, name=T[s]["name"], region=ans, tiles=T[s]["answer"], same=ok, labels_same=lab_r == lab_t))
    L = json.loads((O / "log.json").read_text()); reg = [l for l in L if "/max/" in l["url"]]; sm = [l for l in L if "full/1024," in l["url"] and l["status"] == 200]
    res = dict(same=same, differ=diff, labels_same=sum(r["labels_same"] for r in rows),
               region=dict(requests=len(reg), failed=sum(l["status"] != 200 for l in reg), MB=round(sum(l["bytes"] for l in reg) / 1e6, 1),
                           median_s=float(np.median([l["s"] for l in reg])), max_s=max(l["s"] for l in reg)),
               small=dict(requests=len(sm), MB=round(sum(l["bytes"] for l in sm) / 1e6, 2), median_s=float(np.median([l["s"] for l in sm]))),
               tiles=dict(requests=tile_req, MB=round(tile_bytes / 1e6, 1)),
               pixel_mean_abs_diff=dict(median=round(float(np.median(px)), 2), max=round(max(px), 2)), rows=rows)
    (O / "score.json").write_text(json.dumps(res, indent=1, ensure_ascii=False)); print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))
    for r in rows:
        if not r["same"] or not r["labels_same"]: print(r)

if __name__ == "__main__": globals()[sys.argv[1]]()
