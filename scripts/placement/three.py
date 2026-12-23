"""The three 2nd-edition records left on 22 Dec, placed by their printed degree lines (same method and accepting rule as docs/research/degree-lines-12.md).
Every number and pixel read by Claude on the half-size pictures, 22 Dec 2026. Thakhek prints ticks and crosses only (as Luan Chau): rough fit on its ticks."""
import json, numpy as np, degree_lines as D
from pathlib import Path
SHEETS = {
 "Cao-Bang (W) 2nd": ("8553f73b", [("lon",115.0,153,310),("lon",115.2,1183,310),("lon",115.4,2213,310),("lat",25.4,142,1219),("lat",25.2,142,2337)],
     [(153,343),(2248,343),(2248,3330),(153,3330)], {"NW":(0,653),"NE":(37.5,653),"SW":(0,600)}, "lines"),
 "Thakhek 2nd": ("01b90431", [("lon",113.7,350,276),("lon",113.9,1451,276),("lon",114.0,2004,276),("lon",114.1,2555,276),("lon",114.2,3106,276),
     ("lat",19.5,3190,282),("lat",19.4,3190,860),("lat",19.3,3190,1437),("lat",19.2,3190,2015),("lat",19.1,3190,2594),("lat",19.0,3188,3172)],
     [(163,276),(3190,277),(3188,3180),(163,3180)], {}, "ticks"),
 "Vientiane Ban Keun 2nd": ("a2aef484", [("lon",111.2,263,265),("lon",111.4,1326,265),("lon",111.6,2387,265),("lon",111.8,3450,265),("lon",111.8,3375,4946),
     ("lat",20.6,152,302),("lat",20.4,148,1426),("lat",20.2,148,2548),("lat",20.0,146,3670),("lat",19.8,146,4796)],
     [(150,262),(3685,262),(3670,4946),(150,4946)], {}, "lines"),
}
out = {}
for name, (p, marks, frame, pk, kind) in SHEETS.items():
    i = next(k for k in D.NAME if k.startswith(p)); g, full = D.picture(i)
    A, miss = D.rough(marks, top=frame[:2] if not name.startswith("Vient") else None); F = np.array(frame, float); box = [*F.min(0), *F.max(0)]
    r = {"sheet": i, "edition": "2nd", "rough_miss_m": [round(float(x) * .9 * 1.11) for x in miss]}
    if kind == "lines":
        A, info = D.place(g, A, box, F); r.update(info, **D.verdict(A, info, full))
    c = D.to_km(A, F); r["corners_km"] = {k: [round(float(x), 2) for x in q] for k, q in zip(("NW","NE","SE","SW"), c)}
    r["against_printed_km"] = {k: round(float(np.hypot(*(np.array(r["corners_km"][k]) - v))), 2) for k, v in pk.items()}
    r["affine_half_px_to_km"] = A.tolist(); r["full"] = full; out[name] = r
    print("\n" + name, "| rough", r["rough_miss_m"], "|", {k: r.get(k) for k in ("accepted","why","m_per_px","lines","miss_median_m","left_out_m")}, "\n   corners", r["corners_km"], "\n   off print", r["against_printed_km"], flush=True)
Path("/private/tmp/claude-501/s/588801336522/scratchpad/dl3/three.json").write_text(json.dumps(out, indent=1))
