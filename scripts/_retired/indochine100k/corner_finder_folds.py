"""Rough corners for every sheet of the run from a model that never saw it (docs/research/corner-finder-folds.md).
fetch: python3 <this> fetch   |   train + predict: <torch venv> <this> train"""
import json, math, random, sys, time, urllib.request
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; T = REPO / "work/indochine-100k"; CF = T / "corner-finder"; OUT = CF / "folds"; OUT.mkdir(exist_ok=True)
IDS = {"1st": sorted({r["sid"] for r in json.load(open(T / "corner-audit-325/audit.json"))}), "2nd": sorted(json.load(open(T / "corners-refined-all-561.json")))}
K, SEED, STOP, SCHEDULE = 5, 20261219, 36, 60

def fetch():
    log = CF / "requests.log"; used = len(log.read_text().splitlines()); bad = 0
    for u in sorted({u for v in IDS.values() for u in v}):
        for ext, tail in ((".jpg", "full/1024,/0/default.jpg"), (".info.json", "info.json")):
            p = CF / f"img/{u}{ext}"
            if p.exists(): continue
            used += 1; assert used <= 1200, "request cap"
            time.sleep(1); url = f"https://iiif.maparchive.vn/iiif/{u}/{tail}"
            try:
                p.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "vma-placement-check"}), timeout=60).read()); note, bad = "ok", 0
            except Exception as e:
                note = f"ERR {e}"; bad += 1
                if bad >= 3 or getattr(e, "code", 0) == 429 or getattr(e, "code", 0) >= 500: sys.exit(f"stop: {url} {e}")
            with open(log, "a") as f: f.write(f"{url} {note}\n")
    miss = [u for v in IDS.values() for u in v if not (CF / f"img/{u}.jpg").exists() or not (CF / f"img/{u}.info.json").exists()]
    print("requests in total", used, "| sheets without an overview", len(miss), miss)

def train():
    import numpy as np, torch
    sys.path.insert(0, str(CF)); import cf
    man = json.load(open(CF / "manifest.json")); fold = {}
    for e, ids in IDS.items():
        q = list(ids); random.Random(SEED).shuffle(q); fold.update({u: i % K for i, u in enumerate(q)})
    have = [u for u in fold if (CF / f"img/{u}.jpg").exists() and (CF / f"img/{u}.info.json").exists()]
    data = {u: cf.load(u) for u in have}; lab = {u: man[e][u]["corners"] for e in IDS for u in man[e] if u in data}
    dev = torch.device("mps"); pred = {}
    for k in range(K):
        w = OUT / f"fold{k}.pt"; net = cf.Net().to(dev)
        if not w.exists():
            torch.manual_seed(k); net = cf.Net().to(dev); rng = random.Random(k)
            U = sorted(u for u in lab if fold[u] != k); X = np.stack([data[u][0] for u in U])
            P = np.array([[[lab[u][c][0] / data[u][1][0], lab[u][c][1] / data[u][1][1]] for c in cf.CN] for u in U], dtype=np.float32)
            opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-4); n = math.ceil(len(U) / 4)
            sch = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-3, total_steps=SCHEDULE * n, pct_start=.15); t0 = time.time()
            for ep in range(STOP):
                net.train(); perm = np.random.RandomState(k * 1000 + ep).permutation(len(U)); tl = 0
                for i in range(0, len(U), 4):
                    ix = perm[i:i + 4]; x = torch.from_numpy(X[ix]).permute(0, 3, 1, 2).float().div(255).to(dev)
                    x, p = cf.augment(x, torch.from_numpy(P[ix]), rng, dev); lo = net(x)
                    loss = cf.focal(lo, cf.heat(p.to(dev), lo.shape[2], lo.shape[3])); opt.zero_grad(); loss.backward(); opt.step(); sch.step(); tl += float(loss)
                if ep % 6 == 5: print(f"fold {k} epoch {ep + 1} loss {tl / n:.3f} {time.time() - t0:.0f}s", flush=True)
            torch.save(net.state_dict(), w)
        net.load_state_dict(torch.load(w, map_location=dev)); mine = [u for u in have if fold[u] == k]
        pr = cf.predict(net, np.stack([data[u][0] for u in mine]), dev)
        for u, q in zip(mine, pr):
            sx, sy = data[u][1]; pred[u] = {"fold": k, "corners": {c: [float(q[j, 0] * sx), float(q[j, 1] * sy)] for j, c in enumerate(cf.CN)}, "peak": [round(float(v), 3) for v in q[:, 2]]}
        print(f"fold {k} done, {len(mine)} sheets predicted", flush=True)
    json.dump(pred, open(OUT / "rough-corners.json", "w"), indent=1)
    for e, ids in IDS.items():
        U = [u for u in ids if u in lab]; er = np.array([[math.dist(pred[u]["corners"][c], lab[u][c]) for c in cf.CN] for u in U]); r = cf.REACH[e]
        print(e, len(U), "labelled sheets | corners in reach", int((er <= r).sum()), "of", er.size, "| all four", int((er <= r).all(1).sum()), "| max", round(float(er.max())))

{"fetch": fetch, "train": train}[sys.argv[1]]()
