"""Blind corner clicks on the sheets a run stopped at a corner, and what they are worth (rule: docs/research/placed-with-help.md). Saved tiles only.

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/placement/help_corners.py draw | page | take | plant | score

draw   the windows, once                take   the clicks -> one answer file per sheet, then the run's steps on them
plant  the same with one corner moved   score  against the rule, once"""

import json, math, random, sys
from collections import Counter
from http.server import ThreadingHTTPServer
from pathlib import Path
import numpy as np
import corner_clicks_561 as C
from vma_place import cut, help, record, store
from vma_place.paths import REPO

RUN, S, JIT, PORT = "modules-2026-12-20-a", 480, 60, 8844
BASE, A = REPO / "work/placement/runs" / RUN, REPO / "work/placement/answers" / RUN
W = A / "page"; C.DRAW, C.ANSWERS, C.CROPS, KEY = W / "draw.json", W / "clicks.json", W / "crops", W / "key.json"
OLD = "Click the corner of the <b>thin inner frame line</b> (the line the tick marks stand on), not the thick outer border."
assert C.PAGE.count(OLD) == 1 and C.PAGE.count("show();}\ndocument") == 1
C.PAGE = C.PAGE.replace(OLD, "Click the corner of <b>the map's own frame</b>, where the map picture ends. Other lines may cross near it.").replace(
    "show();}\ndocument", "show();if(S.every(o=>o.status))$('msg').textContent='All done. Tell Claude you are done.';}\ndocument")
load = lambda f: json.loads(Path(f).read_text())
ed_of = lambda r: "2nd" if r["route"] == "catalogue first" else "1st"


def draw():
    assert not C.DRAW.exists(), "the draw is made once"
    R = record.records(RUN); rng = random.Random(20261226); store.UNDER, store.ROOT = None, BASE / "results"
    win = [(ed_of(r), r["sheet"], c, True) for r in R if r["needs"] and r["needs"][0]["task"] in ("corner", "corners") for c in r["needs"][0]["at"]]
    win += [(ed_of(r), r["sheet"], rng.choice(record.CORNERS), False) for r in rng.sample([r for r in R if r["state"] == "placed"], 12)]
    rng.shuffle(win); cut.tools(); C.CROPS.mkdir(parents=True); out, key = [], []
    for n, (ed, i, c, asked) in enumerate(win):
        w = store.load(ed, "cut", i)["answer"]["cuts"][f"window_{c}"]; X, Y, ww, hh = w["box"]; q = store.load(ed, "corners", i)["answer"][c]["px"]
        x, y = X + (ww - S) // 2 + rng.randint(-JIT, JIT), Y + (hh - S) // 2 + rng.randint(-JIT, JIT)
        im = cut.picture(i, w).convert("RGB"); assert im.size == (ww, hh) == (600, 600)
        im.crop((x - X, y - Y, x - X + S, y - Y + S)).save(C.CROPS / f"{n}.png")
        out.append({"i": n, "corner": c}); key.append({"i": n, "list": ed, "sheet": i, "corner": c, "x0": x, "y0": y, "program": q, "asked": asked})
    C.DRAW.write_text(json.dumps({"windows": out}, indent=1)); KEY.write_text(json.dumps(key, indent=1))
    print(len(out), "windows;", sum(k["asked"] for k in key), "asked, on", len({k["sheet"] for k in key if k["asked"]}), "sheets")


def clicks() -> list[dict]:
    a = load(C.ANSWERS); K = load(KEY); assert len(a) == len(K), f"{len(K) - len(a)} windows not answered"
    for k in K:
        v = a[str(k["i"])]; k.update(click=[k["x0"] + v["x"], k["y0"] + v["y"]] if v["status"] == "click" else None, secs=min(v["secs"], 60), at=v["at"])
    return K


def take():
    sheets: dict = {}
    for k in clicks():
        if k["asked"]: sheets.setdefault(k["sheet"], []).append(k)
    for i, v in sheets.items():
        (A / i).mkdir(exist_ok=True)
        (A / i / "corner.json").write_text(json.dumps({"sheet": i, "task": "corner", "answer": {k["corner"]: k["click"] or "cannot tell" for k in v}, "by": "Tuệ", "at": max(k["at"] for k in v),
            "seconds": round(sum(k["secs"] for k in v), 1), "blind": True, "page": "scripts/placement/help_corners.py"}, indent=1, ensure_ascii=False))
    sys.exit(help.command(RUN))


def plant():
    ok = [r for r in record.records(RUN) if r["state"] == "placed with help"]; rng = random.Random(20261227)
    for px in (60, 25):
        for r in ok:
            a = load(A / r["sheet"] / "corner.json"); c = rng.choice([c for c, p in a["answer"].items() if p != "cannot tell"]); t = rng.uniform(0, 2 * math.pi)
            a["answer"][c] = [a["answer"][c][0] + px * math.cos(t), a["answer"][c][1] + px * math.sin(t)]; a["planted"] = {"corner": c, "px": px}
            f = BASE / f"helped-planted-{px}/answers" / r["sheet"] / "corner.json"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(a, indent=1))
        if rc := help.command(RUN, str(BASE / f"helped-planted-{px}/answers"), f"helped-planted-{px}"): sys.exit(rc)


def reference() -> dict:
    """{sheet: a function, record -> largest distance in m to the reference run's placement}, for the sheets that run placed. As score/deviation.py and score/own_print.py."""
    from old_runner import route_325 as R
    P = REPO / "work/placement/runs/indochine-100k/2026-12-16-corpus-o"; out = {}; fixes = load(REPO / "work/placement/inputs/reference-corner-fixes.json")["sheets"]
    fit = lambda px, to: np.linalg.lstsq(np.c_[np.array(px, float), np.ones(len(px))], np.array(to, float), rcond=None)[0]

    def far(r, px, ll):
        g = r["placement"]["gcps"]; a, b = fit([x["pixel"] for x in g], [x["lonlat"] for x in g]), fit(px, ll); p = np.array([[*x, 1] for x in [*[x["pixel"] for x in g], *px]], float)
        d = p @ a - p @ b; return float(np.hypot(d[:, 0] * 111320 * math.cos(math.radians(float((p @ a)[:, 1].mean()))), d[:, 1] * 110574).max())

    for v in load(P / "indochine-100k-2nd/routing.json")["placed"].values(): out[v["sheet"]] = lambda r, v=v: far(r, [x["pixel"] for x in v["gcps"]], [x["lonlat"] for x in v["gcps"]])
    j = load(P / "indochine-100k-1st/routing.json"); placed = {v["sheet"] for v in j["placed"].values()}; shapes = R.sheets(); at_corner = lambda f: {"NW": (f[0], f[3]), "NE": (f[1], f[3]), "SE": (f[1], f[2]), "SW": (f[0], f[2])}; m = lambda f, c: tuple(1000 * v for v in at_corner(f)[c])

    def far_km(r, at, km):
        q = {c: v["px"] for c, v in r["corners"].items()}; p = [q[c] for c in q]; f = r["placement"]["frame_km"]; k = sorted(at)
        return float(np.hypot(*(R.fit(p, [m(f, c) for c in q])(p) - R.fit([at[c] for c in k], [m(km, c) for c in k])(p)).T).max())

    for v in j["rows"].values():
        i = v["sheet"]; km = (v.get("frame") or {}).get("km")
        at = {c: a["new"] for c, a in shapes[i]["audit"].items() if a.get("ok") and a.get("new")} | {c: a["click"] for c, a in fixes.get(i, {}).items()}
        if i in placed and km and len(at) >= 2: out[i] = lambda r, at=at, km=km: far_km(r, at, km)
    return out


def score(trial: bool = False):
    REF = reference()
    if trial:      # the measure itself, on what the run placed: must give the known distances
        store.ROOT, d = BASE / "results", []
        for r in record.records(RUN):
            if r["state"] == "placed" and r["sheet"] in REF: d.append((round(REF[r["sheet"]](r)), r["sheet"][:8]))
        print(len(d), "compared,", sum(x <= 100 for x, _ in d), "within 100 m, largest", sorted(d)[-4:]); return
    out = W / "score.json"; assert not out.exists(), "scored once"
    K = clicks(); R = {r["sheet"]: r for r in record.records(RUN)}; e = [round(math.dist(k["click"], k["program"]), 1) if k["click"] else None for k in K if not k["asked"]]
    ask = sorted({k["sheet"] for k in K if k["asked"]}); got = [i for i in ask if R[i]["state"] == "placed with help"]; far = {i: round(REF[i](R[i])) for i in got if i in REF}
    stopped = {}
    for px in (60, 25):
        n = 0
        for i in got:
            f = next((BASE / f"helped-planted-{px}").glob(f"*/{record.LAST[ed_of(R[i])]}/{i}.json")); n += bool(load(f)["declined"])
        stopped[px] = n
    good = sum(x is not None and x <= 5 for x in e); over = sum(v > 100 for v in far.values()); secs = sum(k["secs"] for k in K if k["asked"])
    res = {"ordinary_within_5px": f"{good} of 12", "ordinary_px": e, "sitting_counts": good >= 10, "placed_with_help": f"{len(got)} of {len(ask)}", "by_edge": dict(Counter(R[i]["edge"] for i in got)), "asked_by_edge": dict(Counter(R[i]["edge"] for i in ask)),
           "useful": len(got) >= 14, "compared": len(far), "over_100m": over, "right": "pass" if not over else "open" if over == 1 else "fail", "planted_stopped": {f"{p} px": f"{n} of {len(got)}" for p, n in stopped.items()}, "wrong_clicks_caught": stopped[60] >= 0.9 * len(got),
           "seconds": {"all asked": round(secs), "per window": round(secs / sum(k["asked"] for k in K), 1), "per sheet placed": round(secs / max(len(got), 1), 1)}, "cannot_tell": sum(not k["click"] for k in K if k["asked"]),
           "sheets": [{"sheet": i, "name": R[i]["name"], "edge": R[i]["edge"], "state": R[i]["state"], "why": R[i]["why"], "m_from_reference": far.get(i)} for i in ask]}
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False)); print(json.dumps({k: v for k, v in res.items() if k != "sheets"}, indent=1, ensure_ascii=False))
    for s in res["sheets"]: print(s["sheet"][:8], s["edge"], s["name"], "|", s["state"], "|", "; ".join(s["why"]), "|", s["m_from_reference"])


if __name__ == "__main__":
    if sys.argv[1] == "page": print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), C.H).serve_forever()
    else: {"draw": draw, "take": take, "plant": plant, "score": score, "trial": lambda: score(True)}[sys.argv[1]]()
