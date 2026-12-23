"""Colab fetches print-vote tiles itself (rule: docs/research/colab-tiles.md). python3 colab_tiles_test.py"""
import hashlib, json, subprocess, sys, tarfile, tempfile, time
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, "scripts/indochine100k"); sys.path.insert(0, "work/placement")
import cell_from_print_both as B
from vma_place import tiles as TL
B.O = B.W / "print-cell-561"; O = B.W / "colab-tiles-test"; O.mkdir(exist_ok=True)
R2 = lambda u: "https://tiles.maparchive.vn/tiles/" + u[len("https://iiif.maparchive.vn/iiif/"):]
sheets = B.J(B.O / "draw.json")["sets"]["all2"][:5]; job = []
for s, k, ax, b in B.boxes("all2"):
    if s not in sheets: continue
    u = TL.plan([(B.BASE + s, b[0], b[1], b[2] - b[0], b[3] - b[1], b[2] - b[0], "default")], crop_cache=False)["tile_urls"]
    job.append(dict(strip=f"{s}_all2_{k}", box=b, tiles=[(url.split("/")[-4], R2(url)) for url in u]))
WORKER = r'''
import hashlib, json, time, requests, numpy as np, PIL
from PIL import Image
from io import BytesIO
job = json.load(open("job.json")); out = {"tiles": {}, "strips": {}, "log": []}
S = requests.Session(); S.headers["User-Agent"] = "vma-placement-test"
t0 = time.time()
for j in job:
    b = j["box"]; im = Image.new("RGB", (b[2] - b[0], b[3] - b[1]), "white")
    for reg, url in j["tiles"]:
        t = time.time(); r = S.get(url, timeout=60); out["log"].append([r.status_code, len(r.content), round(time.time() - t, 3)])
        if r.status_code != 200: continue
        o = BytesIO(); Image.open(BytesIO(r.content)).convert("RGB").save(o, format="JPEG", quality=90)   # as vma_core/iiif.py:343
        out["tiles"][url] = hashlib.sha256(o.getvalue()).hexdigest()
        x, y, w, h = map(int, reg.split(",")); t = Image.open(BytesIO(o.getvalue())).convert("RGB")
        im.paste(t if t.size == (w, h) else t.resize((w, h)), (x - b[0], y - b[1]))
    out["strips"][j["strip"]] = hashlib.sha256(np.asarray(im).tobytes()).hexdigest()
out["seconds"] = round(time.time() - t0, 1); out["pillow"] = PIL.__version__
from PIL import features; out["libjpeg"] = features.version("jpg")
json.dump(out, open("out.json", "w")); print("DONE")
'''
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp); (tmp / "job.json").write_text(json.dumps(job)); (tmp / "worker.py").write_text(WORKER)
    with tarfile.open(tmp / "job.tgz", "w:gz") as t:
        for n in ("job.json", "worker.py"): t.add(tmp / n, arcname=n)
    run = lambda *a, limit=600, **k: subprocess.run(["colab", *a], capture_output=True, text=True, timeout=limit, **k)
    S = "vmatiles"; t0 = time.time()
    r = run("new", "-s", S); assert r.returncode == 0, r.stdout + r.stderr
    try:
        assert run("upload", "-s", S, str(tmp / "job.tgz"), "/content/job.tgz").returncode == 0
        r = run("exec", "-s", S, "--timeout", "500", input="import subprocess\nprint(subprocess.run('cd /content && tar xzf job.tgz && python worker.py', shell=True, capture_output=True, text=True))\n", limit=560)
        print(r.stdout[-800:])
        assert run("download", "-s", S, "/content/out.json", str(O / "colab-out2.json")).returncode == 0
    finally:
        run("stop", "-s", S)
    wall = round(time.time() - t0)
C = json.loads((O / "colab-out2.json").read_text())
tile_same = tile_diff = 0
for j in job:
    for reg, url in j["tiles"]:
        iurl = "https://iiif.maparchive.vn/iiif/" + url[len("https://tiles.maparchive.vn/tiles/"):]
        p = B.CACHE / f"l0_{hashlib.md5(iurl.encode()).hexdigest()}.jpg"
        same = p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == C["tiles"].get(url); tile_same += same; tile_diff += not same
strip_same = sum(hashlib.sha256(np.asarray(Image.open(B.O / "strips" / f"{j['strip']}.png").convert("RGB")).tobytes()).hexdigest() == C["strips"][j["strip"]] for j in job)
import PIL; from PIL import features
L = C["log"]
res = dict(strips=len(job), strips_same=strip_same, tiles=len(L), tiles_same=tile_same, tiles_differ=tile_diff,
           failed=sum(l[0] != 200 for l in L), MB=round(sum(l[1] for l in L) / 1e6, 1), colab_fetch_seconds=C["seconds"],
           median_s=float(np.median([l[2] for l in L])), wall_seconds_incl_vm=wall,
           colab=dict(pillow=C["pillow"], libjpeg=C["libjpeg"]), laptop=dict(pillow=PIL.__version__, libjpeg=features.version("jpg")))
(O / "result2.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
print("PASS" if strip_same == len(job) and tile_diff == 0 and res["failed"] == 0 else "FAIL")
