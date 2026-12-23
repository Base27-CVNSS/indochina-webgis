"""After pick_three.py score: the picks beside the rivers-and-hills referee, and the per-edition estimate without clicks judged wrong (development).
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/pick_three_after.py"""
import collections, json
import numpy as np
import click_referee as C, blind_targeted as T
A, M = T.A, T.M

def main():
    S = [r for r in json.loads((M.ROOT / "pick-three/score.json").read_text())["rows"] if r["kind"] == "far"]
    ref = json.loads((M.ROOT / "river-check/referee.json").read_text())["rows"] + json.loads((M.ROOT / "blind-targeted/referee.json").read_text())
    ct = collections.Counter()
    for s in S:
        c = sorted((r for r in ref if (r["ed"], r["sheet"]) == (s["ed"], s["sheet"])), key=lambda r: abs(C.size(r["click"]) - s["miss"]))
        if not c or abs(C.size(c[0]["click"]) - s["miss"]) >= 360: ct[str(s["pick"]), "not run"] += 1; continue    # 1st edition moved up to 347 m since
        a = C.answer(c[0])
        k = None if a is None else "sheet in place" if C.size(a) <= 400 else "sheet off"; ct[str(s["pick"]), k] += 1
        if k: print(s["ed"], s["name"], s["miss"], "pick", s["pick"], "| rivers and hills:", k, round(C.size(a)))
    print({f"{a} / {b}": n for (a, b), n in ct.items()})
    wrong = {(r["ed"], r["sheet"], r["test"], r["i"]) for r in S if r["pick"] == "sheet"}
    d = json.loads((T.W / "draw.json").read_text()); rows = json.loads((T.W / "score.json").read_text())["rows"]
    print("as scored", {ed: T.edition(ed, rows, d) for ed in ("1st", "2nd")})
    def points(folders):
        P = {}
        for f in folders:
            for s, v in json.loads((M.ROOT / f / "points.json").read_text())["sheets"].items():
                for ed in ("1st", "2nd"):
                    if (ed, s) in A.pub and len(v["pairs"]):
                        m = T.misses(T.L[ed]["ann"][s], v["pairs"]); P.setdefault((ed, s), []).extend((f, i, float(x)) for i, x in enumerate(m))
        return P
    full, old = points(T.SHOWN), A.points(T.SHOWN)
    for k, v in old.items(): assert len(v) == len(full[k]) and abs(np.median([A.size(e) for _, e in v]) - np.median([x for *_, x in full[k]])) < 1, k
    keep = {k: [(f, (x, 0.)) for f, i, x in v if (*k, f, i) not in wrong] for k, v in full.items()}
    keep = {k: v * 2 if len(v) == 1 < len(full[k]) else v for k, v in keep.items()}                # one point left of several: it stands alone
    A.points = lambda folders: keep
    tg = points(("blind-targeted",)); new = [dict(r, miss=float(np.median([x for f, i, x in tg[k] if (*k, f, i) not in wrong]))) for r in rows for k in [(r["group"][:3], r["sheet"])]]
    res = {ed: T.edition(ed, new, d) for ed in ("1st", "2nd")}; print("without", len(wrong), "clicks judged wrong", res)
    (M.ROOT / "pick-three/after.json").write_text(json.dumps(dict(referee={f"{a} / {b}": n for (a, b), n in ct.items()}, without_clicks_judged_wrong=res), indent=1))

if __name__ == "__main__": main()
