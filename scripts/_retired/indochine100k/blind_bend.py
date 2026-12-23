"""Fresh blind clicks for the bend to rivers (rule: docs/research/blind-test-bend.md). Page and clicks are blind_harm_325's.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/blind_bend.py draw | estimate | check
  ... VMA_TILES_R2=1 ... fetch   (half-size pictures, tiles host only)
  ... serve                      (http://127.0.0.1:8838)
  ... score                      (once, when the sitting is over)
Run from the vma-indochine root."""
import hashlib, json, math, random, sys
import numpy as np
import blind_mixed as M, river_bend as RB

M.W, M.SEED, M.PORT, M.EVERY, M.REPEATS = M.ROOT / "blind-bend", "bend", 8838, 5, 3
W, B, RT, AA = M.W, M.B, M.RT, RB.AA
OFF = RB.OUT / "offsets.json"; sha = lambda: hashlib.sha256(OFF.read_bytes()).hexdigest()[:12]
ann = lambda s: AA.L["2nd"]["ann"][s]
B.NOTE = '<div style="font-weight:bold">This time: keep off rivers and streams if you can. Best: crossroads, villages, temples, hill tops. Any spot in the red box will do.</div>'

def at(sid):
    """(u, v) in 0..1 across and down the printed frame -> scan pixel."""
    v = ann(sid)["items"][0]["target"]["selector"]["value"]; p = np.array([[float(x) for x in q.split(",")] for q in v.split('points="')[1].split('"')[0].split()]); assert len(p) == 4
    s, d = p.sum(1), p[:, 0] - p[:, 1]; nw, se, ne, sw = p[s.argmin()], p[s.argmax()], p[d.argmax()], p[d.argmin()]
    def f(u, v):
        u, v = np.atleast_1d(u)[:, None], np.atleast_1d(v)[:, None]; return (nw * (1 - u) + ne * u) * (1 - v) + (sw * (1 - u) + se * u) * v
    return f

def draw():
    out = W / "draw.json"; assert not out.exists(), "the draw is made once"
    F = RB.field()[0]; seen = M.clicked(); g = (np.arange(8) + .5) / 24; u, v = [x.ravel() for x in np.meshgrid(g, g)]; boxes = {}
    for s in sorted(RB.SIDS):
        if s in seen: continue
        f, w = at(s), B.warp(ann(s)); ok = [b for b in range(9) if (np.hypot(*F(RT.bonne(w(f(u + b % 3 / 3, v + b // 3 / 3)))).T) >= 300).mean() >= .6]
        if ok: boxes[s] = random.Random(f"{M.SEED}:{s}").sample(ok, min(4, len(ok)))
    order = sorted(boxes); random.Random(f"{M.SEED}:order").shuffle(order)
    W.mkdir(exist_ok=True); (W / ".gitignore").write_text("*\n!draw.json\n!.gitignore\n")
    out.write_text(json.dumps(dict(seed=M.SEED, offsets_sha=sha(), order=order, boxes=boxes, names={s: AA.pub[("2nd", s)] for s in order}), indent=1, ensure_ascii=False)); print("sheets", len(order), "boxes", [len(b) for b in boxes.values()])

def quarters(sid):
    from PIL import Image
    d = json.loads((W / "draw.json").read_text()); im = np.asarray(Image.open(B.PICS / f"{sid}.jpg").convert("RGB"), float); k = im.shape[1] / B.sheet_sizes()[sid][0]; f = at(sid)
    g_ = im.mean(2); mark = np.abs(np.diff(g_, axis=0, prepend=g_[:1])) + np.abs(np.diff(g_, axis=1, prepend=g_[:, :1])) > 40;   # drawn detail, not flat sea
    r = int(im.shape[1] / 40); out = []
    for b in d["boxes"][sid]:
        x0, y0 = b % 3 / 3, b // 3 / 3; g = (np.arange(3) + .5) / 9; u, v = [x.ravel() for x in np.meshgrid(g, g)]; c = f(u + x0, v + y0) * k
        ink = [mark[max(0, int(y) - r):int(y) + r, max(0, int(x) - r):int(x) + r].mean() for x, y in c]
        out.append(dict(quarter="any clear spot", box=(f(np.array([0, 1, 1, 0]) / 3 + x0, np.array([0, 0, 1, 1]) / 3 + y0) * k).tolist(), spots=[c[i].tolist() for i in np.argsort(ink)[::-1]]))
    return (out * 4)[:4]                        # fewer than 4 boxes: the first ones come back

def queue(points=None): return list(json.loads((W / "draw.json").read_text())["order"])

def setup():
    d = json.loads((W / "draw.json").read_text()); assert d["offsets_sha"] == sha(), "the bend changed"
    sizes = {s: [ann(s)["items"][0]["target"]["source"][x] for x in ("width", "height")] for s in d["order"]}
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE, B.SEED, B.PER_SHEET = W, W / "pictures", W / "points.json", M.PORT, 0, M.SEED, 2
    B.published, B.sheet_sizes, B.sheet_names, B.quarters = ann, lambda: sizes, lambda: {s: f"sheet {n:02d}" for n, s in enumerate(d["order"], 1)}, quarters
    M.queue = queue; B.queue, B.repeat_due, B.undo_is_repeat, B.reset_repeats = queue, M.repeat_due, M.undo_is_repeat, M.reset_repeats
    return d, sizes

def have(s, size):
    """A half-size picture of this sheet already on disk, from an earlier page."""
    from PIL import Image
    for f in [M.ROOT / "approve-cache" / f"{s}.sharp.jpg", B.M.resolve() / "approve-cache" / f"{s}.sharp.jpg", *M.ROOT.glob(f"*/pictures/{s}.jpg")]:
        if f.exists() and abs(Image.open(f).width - size[0] / 2) <= 2: return f

def estimate():
    d, sizes = setup(); need = []; B.PICS.mkdir(exist_ok=True)
    for s in d["order"]:
        f = have(s, sizes[s])
        if not f: need.append(s)
        elif not (B.PICS / f"{s}.jpg").exists(): (B.PICS / f"{s}.jpg").write_bytes(f.read_bytes())
    print("pictures", len(d["order"]), "to fetch", len(need), "requests about", sum(math.ceil(sizes[s][0] / 512) * math.ceil(sizes[s][1] / 512) + 1 for s in need))

def judge(rows):
    """rows: (sheet, now, bent, metres to today's water), clicks in moved ground."""
    by = {}; [by.setdefault(r[0], []).append(r[1:3]) for r in rows]; S = np.array([np.median(v, 0) for v in by.values()]).reshape(-1, 2); dry = np.array([r[1:3] for r in rows if r[3] > 300]).reshape(-1, 2)
    if len(S) < 10: return dict(sheets=len(S), verdict="no verdict")
    n, b = np.median(S, 0); m = dict(A=bool(b <= n * 2 / 3), B=bool((S[:, 1] < S[:, 0]).mean() >= .7), C=bool((S[:, 1] - S[:, 0] > 100).mean() <= .2), D=bool(np.median(dry[:, 1]) <= .75 * np.median(dry[:, 0])) if len(dry) >= 8 else None)
    return dict(sheets=len(S), clicks=len(rows), now_m=round(float(n)), bent_m=round(float(b)), closer=int((S[:, 1] < S[:, 0]).sum()), worse_100=int((S[:, 1] - S[:, 0] > 100).sum()), over_600=[int((S[:, i] > 600).sum()) for i in (0, 1)],
                dry_clicks=len(dry), dry_m=[round(float(x)) for x in np.median(dry, 0)] if len(dry) else None, marks=m, verdict="pass" if all(v is not False for v in m.values()) else "fail")

def water():
    """Distance in metres from a Bonne point to the nearest river or stream line of today's map."""
    from shapely import STRtree, LineString, Point
    import river_sweep as RS
    lines = RS.load()[1]; T = STRtree([LineString(l) for l in lines if len(l) > 1]); return lambda p: float(T.query_nearest(Point(p), return_distance=True)[1][0])

def score():
    out = W / "score.json"; assert not out.exists(), "scored once"
    d, _ = setup(); P = json.loads((B.POINTS).read_text()); F = RB.field()[0]; dist = water(); rows, quiet = [], 0
    for s, v in P["sheets"].items():
        for p in v["pairs"]:
            o = RT.bonne(B.warp(ann(s))(np.array([p["pixel"]], float)))[0]; t = RT.bonne(np.array([[p["modern"][1], p["modern"][0]]]))[0]; c = F(o)[0]
            if np.hypot(*c) < 300: quiet += 1; continue
            rows.append((s, float(np.hypot(*(o - t))), float(np.hypot(*(o - t - c))), dist(t)))
    rep = [float(B.metres(np.array([[m[1], m[0]]]), *r["modern"])[0]) for r in P["repeat_done"] for m in [P["sheets"][r["of"][0]]["pairs"][r["of"][1]]["modern"]]]
    j = judge(rows); j.update(clicks_outside_moved_ground=quiet, repeats_m=[round(x) for x in rep], void=sum(x > 500 for x in rep) > 1, rows=[(d["names"][r[0]], *[round(x) for x in r[1:]]) for r in rows])
    out.write_text(json.dumps(j, indent=1, ensure_ascii=False)); print(json.dumps(j, indent=1, ensure_ascii=False))

def check():
    a = [(i, 1000., 300., 500.) for i in range(12)]; assert judge(a)["verdict"] == "pass"; assert judge([(i, 300., 1000., 500.) for i in range(12)])["verdict"] == "fail"; assert judge(a[:9])["verdict"] == "no verdict"
    assert judge([(i, 1000., 300., 50.) for i in range(12)])["marks"]["D"] is None
    f = water(); import river_sweep as RS; assert f(np.array(RS.load()[1][0])[0]) < 1e-6; print("ok")

if __name__ == "__main__":
    c = sys.argv[1]
    if c in ("draw", "score", "check", "estimate"): globals()[c]()
    else:
        if c == "fetch":                       # IPv6 to the tile host hangs (13 Dec): IPv4 only
            import socket
            _g = socket.getaddrinfo
            def _v4(*a, **k): return _g(*(a[:2] + a[3:] if len(a) > 2 else a), **{**k, "family": socket.AF_INET})
            socket.getaddrinfo = _v4
        setup(); {"fetch": B.fetch, "serve": B.serve}[c]()
