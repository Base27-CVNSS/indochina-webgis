"""The look at the 12 sheets placed by their degree lines (rule: docs/research/degree-lines-12.md; page: look_pair.py).

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/placement python3 scripts/placement/degree_look.py draw | page | take"""
import json, random, sys
from http.server import ThreadingHTTPServer
import numpy as np
from PIL import Image
import degree_lines as D
import look_place as L
import look_pair as P
from look_place import H, W, cut, modules, rd, share, store
from vma_place.paths import REPO

RUN = D.RUN; A = REPO / "work/placement/answers/degree-look"
L.PICS, L.DRAW, L.ANSWERS, P.KEY = A / "pictures", A / "draw.json", A / "answers.json", A / "key.json"
SEED, PORT = 20261223, 8853; LEFT = rd(D.OUT / "left.json")


def load_run():
    ed, placed, gcps = {}, {}, {}
    for e in ("1st", "2nd"):
        for p in (RUN / "results" / e / "verdict").glob("*.json"):
            r = rd(p); ed[p.stem] = e
            if not r["declined"]: placed[p.stem] = r["answer"]["frame"]; gcps[p.stem] = r["answer"]["gcps"]
    return ed, placed, gcps


def on_window(i, aff, window, frame=None):
    """A saved half-size scan drawn on the window's km grid by an affine map from half-size px to km."""
    w, h = cut.scan_size(i); lw = round(w / D.HALF); im = cut.picture(i, cut.cut(i, {"m": ([0, 0, w, h], lw)})["m"]).convert("RGB"); A2 = np.array(aff); inv = np.linalg.inv(A2[:, :2]); k = P.PX
    t = inv @ (np.array([window[0], window[3]]) - A2[:, 2]); m = inv @ np.diag([1 / k, -1 / k]); size = round((window[1] - window[0]) * k), round((window[3] - window[2]) * k)
    out = im.transform(size, Image.AFFINE, (m[0, 0], m[0, 1], t[0], m[1, 0], m[1, 1], t[1]), Image.BICUBIC, fillcolor=(205, 205, 205)); f = frame or window; mask = Image.new("L", size, 0)
    mask.paste(255, tuple(round(n) for n in ((f[0] - window[0]) * k, (window[3] - f[3]) * k, (f[1] - window[0]) * k, (window[3] - f[2]) * k))); return out, mask


def affine_of(i, g, f):
    w, _ = cut.scan_size(i); full = w / round(w / D.HALF); X = np.array([q["pixel"] for q in g]) / full; Q = np.array([[x, y] for y in (f[3], (f[2] + f[3]) / 2, f[2]) for x in (f[0], (f[0] + f[1]) / 2, f[1])]); return np.linalg.lstsq(np.c_[X, np.ones(9)], Q, rcond=None)[0].T


def saved(i): cut.tools(); w, h = cut.scan_size(i); return all(p.exists() for _, p in cut.tile_files(i, [0, 0, w, h], round(w / D.HALF)))


def window_of(r): c = np.array(list(r["corners_km"].values())); return [round(float(v), 2) for v in (c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max())]


def right_of(i, e, f, ed, placed, gcps):
    """The other list's placed sheets there, drawn over the same list's; relief of today where they cover under half."""
    over = sorted((j for j, g in placed.items() if j != i and share(f, g) > .02 and saved(j)), key=lambda j: (ed[j] != e, share(f, placed[j]))); size = round((f[1] - f[0]) * P.PX), round((f[3] - f[2]) * P.PX); im = Image.new("RGB", size, (205, 205, 205)); m = Image.new("L", size, 0)
    for j in over: q, k = on_window(j, affine_of(j, gcps[j], placed[j]), f, placed[j]); im.paste(q, (0, 0), k); m.paste(255, (0, 0), k)
    if np.asarray(m).mean() / 255 < .5: return L.ground_picture(f, L.rivers([f])).resize(size, Image.LANCZOS), []
    return im, over


def draw():
    assert not L.DRAW.exists(), "the draw is made once"
    rng = random.Random(SEED); ed, placed, gcps = load_run(); Q = [{"sheet": r["sheet"], "edition": r["edition"], "trap": False, "shown": window_of(r), "aff": r["affine_half_px_to_km"]} for r in LEFT.values()]
    used = {q["sheet"] for p in (REPO / "work/placement/answers").glob("*look*/key.json") for q in rd(p)}; pool = sorted(i for i in placed if i not in used); rng.shuffle(pool); n = 0
    for i in pool:
        if n == 8: break
        f0 = placed[i]
        if f0[1] - f0[0] != W or f0[3] - f0[2] != H or not saved(i): continue
        x, y = rng.choice([(-W, 0), (W, 0), (0, -H), (0, H)]); f = [f0[0] + x, f0[1] + x, f0[2] + y, f0[3] + y]; a = affine_of(i, gcps[i], f0); a[:, 2] += (x, y)
        if sum(share(f, g) for j, g in placed.items() if j != i and ed[j] != ed[i]) < .95: continue
        Q.append({"sheet": i, "edition": ed[i], "trap": True, "shown": f, "aff": a.tolist()}); n += 1
    assert n == 8; rng.shuffle(Q); L.PICS.mkdir(parents=True); sizes = []
    for n, q in enumerate(Q):
        f = q["shown"]; left, _ = on_window(q["sheet"], q["aff"], f); right, over = right_of(q["sheet"], q["edition"], f, ed, placed, gcps); q.update(n=n, name=D.NAME[q["sheet"]], right=over, right_names=[D.NAME[j] for j in over])
        left.save(L.PICS / f"{n}-0.jpg", quality=85); right.save(L.PICS / f"{n}-1.jpg", quality=85); sizes.append(left.size)
        if not q["trap"]: print(q["name"], f, "beside", q["right_names"] or "relief", flush=True)
    P.KEY.write_text(json.dumps(Q, indent=1, ensure_ascii=False)); L.DRAW.write_text(json.dumps({"questions": len(Q), "sizes": sizes})); (A / ".gitignore").write_text("pictures/\n"); print(len(Q), "questions")


if __name__ == "__main__":
    if sys.argv[1] == "page": print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), P.Page).serve_forever()
    else: {"draw": draw, "take": P.take}[sys.argv[1]]()
