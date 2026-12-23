"""One corner network for both editions (rule: docs/research/corner-unified.md).
The 1st-edition corner U-Net design (corner_model_325: four 384 px cuts, decline when they spread over 3 px, recentre once),
trained on the corners of both editions with the five folds of the rough finder: every sheet's corners come from a model
that never saw that sheet. Windows: the 600 px windows cut around the rough guesses (corner-finder/fresh).

  python3 <this> pack          -> corner-finder/unified/bundle/ (unified.json, img/*.jpg flipped so the map lies lower right)
  <torch python> <this> train <bundle dir>   (Colab) -> <bundle>/fold{k}.pt and <bundle>/preds.json
  python3 <this> score         -> corner-finder/unified/result.json and the counts against the bar"""
import json, math, random, sys, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; T = REPO / "work/indochine-100k"; CF = T / "corner-finder"; OUT = CF / "unified"
C4 = ("NW", "NE", "SE", "SW"); K = 5; SEED = 20261217; SPREAD = 3.0; LIMIT = 12


def flip_xy(c, x, y):
    return (599 - x if c in ("NE", "SE") else x), (599 - y if c in ("SW", "SE") else y)


def labels():
    """Current corners, used as training labels and as the yardstick only. 2nd: corners-refined-all-561.json.
    1st: the v2 U-Net corner where it answered, else the audit corner (the live placement)."""
    lab, ed = {}, {}
    for s, r in json.load(open(T / "corners-refined-all-561.json")).items():
        lab[s] = {c: v["px"] for c, v in r.items() if not v["why"].startswith("none")}; ed[s] = "2nd"   # a declined corner is no label
    for r in json.load(open(T / "corner-audit-325/audit.json")):
        lab.setdefault(r["sid"], {})[r["c"]] = r["live"]; ed[r["sid"]] = "1st"
    for r in json.load(open(T / "corner-audit-325/model-v2/corners-all.json")):
        if r["ok"]: lab[r["sid"]][r["c"]] = r["new"]
    return lab, ed


def pack():
    from PIL import Image
    B = OUT / "bundle"; (B / "img").mkdir(parents=True, exist_ok=True)
    G = json.load(open(CF / "folds/rough-corners.json")); lab, ed = labels(); L = {}
    for sid in sorted(lab):
        for c in C4:
            p = CF / f"fresh/{sid}_{c}.png"
            if not p.exists(): continue
            x0, y0 = json.loads((CF / f"fresh/{sid}_{c}.json").read_text())
            im = Image.open(p).convert("RGB")
            if c in ("NE", "SE"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
            if c in ("SW", "SE"): im = im.transpose(Image.FLIP_TOP_BOTTOM)
            f = f"{sid}_{c}.jpg"; im.save(B / "img" / f, quality=95)
            q = lab[sid].get(c); xy = None
            if q is not None:
                x, y = flip_xy(c, q[0] - x0, q[1] - y0)
                if 40 <= x <= 560 and 40 <= y <= 560: xy = [x, y]      # a label outside the window cannot be learnt from it
            L[f] = {"sid": sid, "c": c, "edition": ed[sid], "fold": G[sid]["fold"], "origin": [x0, y0], "xy": xy}
    (B / "unified.json").write_text(json.dumps(L)); (B / "labels.json").write_text("{}")   # corner_model_325 reads labels.json at import
    print("windows", len(L), "with a usable label", sum(v["xy"] is not None for v in L.values()))


def augment_gpu(X):
    """17 Dec, for speed (the VM's CPU was the bottleneck): corner_model_325.augment done on the GPU for the whole batch,
    same steps, ranges and order as PIL's ImageEnhance (contrast about the grey mean, brightness, colour about grey,
    blur with p 0.3, sigma 0.3-1.0), clipped to 0-255 after each step. X: uint8 (n, h, w, 3) -> float (n, 3, h, w) in 0-1."""
    import torch, torch.nn.functional as F
    x = X.permute(0, 3, 1, 2).float(); n = x.shape[0]; dev = x.device
    u = lambda lo, hi: torch.empty(n, 1, 1, 1, device=dev).uniform_(lo, hi)
    grey = lambda t: (0.299 * t[:, 0:1] + 0.587 * t[:, 1:2] + 0.114 * t[:, 2:3])
    m = grey(x).mean((2, 3), keepdim=True).round()
    x = (m + u(0.7, 1.3) * (x - m)).clamp(0, 255)
    x = (x * u(0.85, 1.15)).clamp(0, 255)
    g = grey(x); x = (g + u(0.6, 1.4) * (x - g)).clamp(0, 255)
    blur = torch.rand(n, device=dev) < 0.3
    if blur.any():
        r = torch.arange(-3, 4, device=dev).float()
        for i in torch.nonzero(blur).flatten().tolist():
            sg = float(torch.empty(1).uniform_(0.3, 1.0)); k = torch.exp(-r ** 2 / (2 * sg * sg)); k = k / k.sum()
            t = x[i:i + 1].reshape(3, 1, *x.shape[2:])
            t = F.conv2d(F.pad(t, (3, 3, 0, 0), mode="replicate"), k.view(1, 1, 1, 7))
            t = F.conv2d(F.pad(t, (0, 0, 3, 3), mode="replicate"), k.view(1, 1, 7, 1))
            x[i] = t.reshape(3, *x.shape[2:])
    return x / 255.0


def target_gpu(XY, M):
    import torch
    yy, xx = torch.meshgrid(torch.arange(M.CUT, device=M.DEV).float(), torch.arange(M.CUT, device=M.DEV).float(), indexing="ij")
    c = torch.tensor(XY, device=M.DEV).float()
    return torch.exp(-((xx[None] - c[:, 0, None, None]) ** 2 + (yy[None] - c[:, 1, None, None]) ** 2) / (2 * M.SIG ** 2))


def train(B):
    import numpy as np, torch, torch.nn.functional as F
    from PIL import Image
    B = Path(B); sys.argv = [sys.argv[0], str(B)]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    L = json.load(open(B / "unified.json"))
    import corner_model_325 as M
    import os; M.EPOCHS = int(os.environ.get("UNIFIED_EPOCHS", M.EPOCHS))   # smoke test only; the run uses 60
    IM = {f: np.asarray(Image.open(B / "img" / f).convert("RGB")) for f in L}
    preds = json.load(open(B / "preds.json")) if (B / "preds.json").exists() else {}
    for k in range(K):
        w = B / f"fold{k}.pt"
        torch.manual_seed(SEED + k); random.seed(SEED + k); np.random.seed(SEED + k)
        net = M.UNet().to(M.DEV)
        if not w.exists():
            tr = sorted(f for f, v in L.items() if v["fold"] != k and v["xy"] is not None)
            opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-4)
            steps = M.EPOCHS * math.ceil(len(tr) / 16)
            sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps); t0 = time.time()
            for ep in range(M.EPOCHS):
                net.train(); random.shuffle(tr); tot = 0
                for b in range(0, len(tr), 16):
                    X, XY = [], []
                    for f in tr[b:b + 16]:
                        x, y = L[f]["xy"]; ox, oy = M.rand_origin(x, y)
                        a, cx, cy = M.cut(IM[f], x, y, ox, oy)
                        X.append(torch.from_numpy(np.ascontiguousarray(a))); XY.append((cx, cy))
                    X = augment_gpu(torch.stack(X).to(M.DEV)); Y = target_gpu(XY, M)
                    loss = F.binary_cross_entropy_with_logits(net(X), Y, pos_weight=torch.tensor(200.0, device=M.DEV))
                    opt.zero_grad(); loss.backward(); opt.step(); sched.step(); tot += loss.item()
                if ep % 10 == 9: print(f"fold {k} epoch {ep + 1} loss {tot:.2f} {time.time() - t0:.0f}s", flush=True)
            torch.save(net.state_dict(), w)
        net.load_state_dict(torch.load(w, map_location=M.DEV)); net.eval()
        for f, v in L.items():
            if v["fold"] != k: continue
            x, y, sp, ht = M.predict(net, IM[f]); re = False
            if sp > SPREAD: x, y, sp, ht = M.predict(net, IM[f], centre=(x, y)); re = True
            preds[f] = {"x": x, "y": y, "spread": sp, "height": ht, "recentred": re}
        (B / "preds.json").write_text(json.dumps(preds)); print(f"fold {k} done", flush=True)
    print("ALL DONE", len(preds), flush=True)


def score():
    B = OUT / "bundle"; L = json.load(open(B / "unified.json"))
    P = json.load(open(OUT / "preds.json")); _, ed = labels(); res = {}
    # yardstick = the one version 2 was scored on (corners_fresh2.py): 2nd all refined corners, 1st the v2 U-Net corners that answered
    lab = {s: {c: v["px"] for c, v in r.items()} for s, r in json.load(open(T / "corners-refined-all-561.json")).items()}
    for r in json.load(open(T / "corner-audit-325/model-v2/corners-all.json")):
        if r["ok"]: lab.setdefault(r["sid"], {})[r["c"]] = r["new"]
    for f, v in L.items():
        p = P[f]; x0, y0 = v["origin"]
        px, py = flip_xy(v["c"], p["x"], p["y"])
        res.setdefault(v["sid"], {})[v["c"]] = None if p["spread"] > SPREAD else [x0 + px, y0 + py]
    tally = {e: {"same": 0, "differs": 0, "declined": 0, "no current": 0} for e in ("2nd", "1st")}
    for sid, cs in res.items():
        e = ed[sid]
        if len(cs) < 4 or any(v is None for v in cs.values()): tally[e]["declined"] += 1; continue
        if len(lab.get(sid, {})) < 4: tally[e]["no current"] += 1; continue
        d = max(math.dist(cs[c], lab[sid][c]) for c in C4)
        tally[e]["same" if d <= LIMIT else "differs"] += 1
    (OUT / "result.json").write_text(json.dumps({"tally": tally, "corners": res}))
    for e in ("2nd", "1st"): print(e, tally[e])


if __name__ == "__main__":
    {"pack": pack, "score": score}.get(sys.argv[1], lambda: train(sys.argv[2]))()
