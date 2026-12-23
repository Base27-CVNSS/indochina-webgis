"""The rivers-and-hills referee (click_referee.py, unchanged) on the targeted test's points. Development: run after the score, changes none.
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/click_referee_targeted.py"""
import json
from multiprocessing import get_context
import click_referee as C

def main():
    L, lines, box, pics = C.RS.load(); pts, names = {}, {}; W = C.M.ROOT / "blind-targeted"
    P = json.loads((W / "points.json").read_text())["sheets"]
    for ed in ("1st", "2nd"):
        for r in L[ed]["rows"]:
            if r["status"] == "public" and P.get(r["id"], {}).get("pairs"): pts[ed, r["id"]] = P[r["id"]]["pairs"]; names[ed, r["id"]] = r["name"]
    C.G["data"] = L, lines, box, pics, pts, names
    with get_context("fork").Pool(4) as pool: rows = [r for x in pool.imap_unordered(C.one, sorted(pts)) for r in x]
    rows.sort(key=lambda r: (r["ed"], r["name"])); (W / "referee.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False, default=lambda x: x.item()))
    good = [r for r in rows if C.size(r["click"]) <= 300]; far = [r for r in rows if C.size(r["click"]) > 600]
    print(len(rows), "points; near", len(good), [C.verdict(r, r["click"]) for r in good].count("right"), "right", [C.verdict(r, r["click"]) for r in good].count("wrong"), "wrong; far", len(far))
    f = lambda v: None if v is None else [round(float(a)) for a in v]
    for r in far: print(r["ed"], r["name"], "click", r["click"], round(C.size(r["click"])), "| rivers", f(r["rivers"]), "hills", f(r["hills"]), "->", C.verdict(r, r["click"]))

if __name__ == "__main__": main()
