import json, sys, math
sys.path.insert(0, "scripts/indochine100k"); sys.path.insert(0, "work/placement")
import grid_cells_561 as G
from pyproj import Transformer
FWD = Transformer.from_crs("+proj=longlat +ellps=clrk80ign +no_defs", G.BONNE, always_xy=True)
W = "work/indochine-100k/"; RUN = "work/placement/runs/indochine-100k/2026-12-16-corpus-o/"
J = lambda p: json.load(open(p))
def cell(bb, ed):  # bbox centre -> cell SW, in the vote's own units (2nd edition adds the false origin 700/1000 km)
    x, y = FWD.transform((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)
    c = [math.floor((x / 1000 - 700) / 37.5) * 37.5, float(math.floor((y / 1000 - 1000) / 50) * 50)]
    return [c[0] + 700, c[1] + 1000] if ed == "2nd" else c
BB = {"1st": {r["id"]: r.get("bbox") for r in J(W + "live-325-2026-12-05.json")["rows"]},
      "2nd": {k: v["row"].get("bbox") for k, v in J(W + "publish-561-live.json")["sheets"].items()}}
NAME = {ed: {r["name"]: r["id"] for r in J(W + "live-compare/live.json")[ed]["rows"]} for ed in ("1st", "2nd")}
HARD = {"S3", "S6", "S10", "S11b", "S12", "S14", "S16"}
mode = sys.argv[1]
for ed, code in (("2nd", "561"), ("1st", "325")):
    PC = J(W + f"print-cell-{code}.json"); r = J(RUN + f"indochine-100k-{ed}/routing.json")
    if mode == "calib":   # does the truth recipe work? placed sheets whose print = catalogue
        ok = n = 0
        for k, v in r["placed"].items():
            s = v["sheet"]; a = (PC.get(s) or {}).get("answer"); bb = BB[ed].get(s)
            if a and bb: n += 1; ok += cell(bb, ed) == [float(a[0]), float(a[1])]
        print(ed, "calibration: bbox cell = print cell on", ok, "of", n, "placed sheets"); continue
    if mode == "score":
        if ed == "2nd":
            import grid_trial_561 as GT; cat = {k: [float(v["x_left"]), float(v["y_bottom"])] for k, v in GT.G.CELLS.items()}
        else:
            from old_runner import route_325 as RR; cat = {k: [float(v["record_nw"][0]), float(v["record_nw"][1] - 50)] for k, v in RR.sheets().items() if v.get("record_nw")}
        placed_cells = {tuple(map(float, (PC.get(v["sheet"]) or {}).get("answer") or [0, 0])) for v in r["placed"].values()}
        for k, v in r["to_person"].items():
            sig = {x.split()[0] for x in v["signals"]}
            s = v.get("sheet") or NAME[ed].get(k)
            a = (PC.get(s) or {}).get("answer")
            if sig & HARD or a is None: continue
            a = [float(a[0]), float(a[1])]
            if not ({"S19", "S15", "S7"} & sig): print("   skip (print agrees):", ed, k, sorted(sig)); continue
            free = tuple(a) not in placed_cells and not any(c == a for o, c in cat.items() if o != s) and sum(1 for x in PC.values() if x.get("answer") and [float(x["answer"][0]), float(x["answer"][1])] == a) == 1
            bb = BB[ed].get(s); t = cell(bb, ed) if bb else None
            verdict = "unscored (no position)" if t is None else "right" if t == a else "WRONG"
            print(f"{ed} {k:28s} {','.join(sorted(sig)):14s} print {a} truth {t} free {free} -> {verdict if free else 'not eligible (cell taken)'}")
