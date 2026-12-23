"""Simulate the switch to three checks (work/placement/CONSOLIDATE.md) side by side with the reference run.
Kept: corners (S3), frame (S10, S11b), cell = print vote. Cell rule (16 Dec, after the misprint):
  print == catalogue -> place;  print != catalogue -> place only if another independent claim (typed or twin cell) equals
  the print, else person;  no print answer -> variant A: person; variant B: the current route (catalogue-led checks).
-> work/indochine-100k/consolidate-sim.json and a printed report."""
import json, sys
from collections import Counter
from pathlib import Path
W = Path("work/indochine-100k"); RUN = Path("work/placement/runs/indochine-100k/2026-12-16-corpus-m")
J = lambda p: json.loads(Path(p).read_text())
KEEP = ("S3", "S10", "S11b")
info = J(W / "cell-from-print-both/draw.json")["info"]

def print_cells():
    """Best print answer per sheet: full-tile sets first (2nd: cell-from-print, rest2), then rest; 1st: dev1, test1, stop1."""
    P = {}
    for f in ["cell-from-print-both/score-rest.json", "cell-from-print-both/score-rest2.json", "cell-from-print-both/score-dev1.json",
              "cell-from-print-both/score-test1.json", "cell-from-print-both/score-stop1.json"] + [f"cell-from-print/score-{k}.json" for k in ("dev", "test", "misfiled", "six")]:
        for r in J(W / f):
            if r.get("answer") or r["sheet"] not in P: P[r["sheet"]] = r.get("answer")
    return P

def same(a, b): return a is not None and b is not None and abs(a[0] - b[0]) < 1 and abs(a[1] - b[1]) < 1

def sim(ed, P):
    R = J(RUN / f"indochine-100k-{ed}/routing.json"); out = {}
    rows = R.get("rows") or {}
    by_name = {}
    for s, i in info.items(): by_name.setdefault(i["name"], []).append(s)
    for n in list(R["placed"]) + list(R["to_person"]):
        placed_now = n in R["placed"]; sig = [] if placed_now else R["to_person"][n]["signals"]
        s = R["placed"][n]["sheet"] if placed_now else (rows.get(n, {}).get("sheet") or next((x for x in by_name.get(n, []) if x in P), (by_name.get(n) or [None])[0]))
        i = info.get(s, {}); p = P.get(s); cat = i.get("catalogue"); frame = i.get("true")
        other = None                                                  # independent claim other than catalogue (1st edition: typed / twin cell)
        if ed == "1st" and rows.get(n, {}).get("frame") and "catalogue cell (print)" not in rows[n]["frame"]["source"]:
            k = rows[n]["frame"]["km"]; other = [k[0], k[2]]
        hard = [x for x in sig if x.split()[0] in KEEP]
        if hard: a = b = "person: " + hard[0]
        elif p is not None and same(p, cat): a = b = "place: print = catalogue"
        elif p is not None and same(p, other): a = b = "place: print = typed/twin"
        elif p is not None: a = b = "person: print != catalogue"
        else: a, b = "person: no print answer", ("place: current route" if placed_now else "person: current route")
        out[n] = dict(sheet=s, std=i.get("std"), now="placed" if placed_now else "person", signals=sig, print=p, catalogue=cat, frame=frame, A=a, B=b)
    return out

def planted(S):
    """Plant the 8 neighbouring cells as the catalogue on every standard sheet with a print answer; accepted if print == planted."""
    n = acc = 0
    for r in S.values():
        if not (r["std"] and r["print"] and r["catalogue"]): continue
        for dx in (-37.5, 0, 37.5):
            for dy in (-50, 0, 50):
                if dx == dy == 0: continue
                n += 1; acc += same(r["print"], [r["catalogue"][0] + dx, r["catalogue"][1] + dy])
    return n, acc

if __name__ == "__main__":
    P = print_cells(); res = {}
    BAD = {"Kralanh (E)", "Kralanh (W)", "Pnom Koulen (E)", "Banteai Srei (W)", "Banteai Srei (E)", "Khong (W)", "Ya Li (E)", "Ban Khana (W)", "Thakhek",
           "Phu Diên Châu (W)", "Phu - Diên (W)", "Phu - Diên (E)", "Vang - Vieng (W)", "Vang - Vieng (E)", "Xieng - Khouang (W)", "Xieng - Thouang (E)"}
    for ed in ("2nd", "1st"):
        S = sim(ed, P); res[ed] = S
        print(f"\n== {ed} edition ({len(S)} records)")
        print("now:", Counter(r["now"] for r in S.values()))
        for v in ("A", "B"): print(f"variant {v}:", Counter(r[v] for r in S.values()).most_common())
        for v in ("A", "B"):
            new = [n for n, r in S.items() if r["now"] == "person" and r[v].startswith("place")]
            lost = [n for n, r in S.items() if r["now"] == "placed" and r[v].startswith("person")]
            print(f" {v}: newly placed {len(new)}: {new}")
            print(f" {v}: newly to a person {len(lost)}")
            print(f" {v}: known-bad newly placed: {[n for n in new if n.replace(' ', '') in {b.replace(' ', '') for b in BAD}]}")
        kb = {n: (r["now"], r["B"], r["print"], r["catalogue"]) for n, r in S.items() if n.replace(" ", "") in {b.replace(" ", "") for b in BAD}}
        print(" known-bad records:"); [print("   ", n, v) for n, v in kb.items()]
        for n in ("S14", "S16"):
            L = {k: (r["now"], r["B"]) for k, r in S.items() if any(x.startswith(n) for x in r["signals"])}
            if L: print(f" {n} sheets:", L)
        print(" planted wrong cells on answered sheets (n, accepted):", planted(S))
        dis = {n: (r["print"], r["catalogue"]) for n, r in S.items() if r["B"] == "person: print != catalogue"}
        print(" print != catalogue:", dis)
    (W / "consolidate-sim.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
