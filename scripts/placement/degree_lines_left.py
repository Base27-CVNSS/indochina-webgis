"""The 12 sheets left (rule: docs/research/degree-lines-12.md). Every number and pixel below was read by Claude on the saved half-size scans, 21 Dec 2026.
marks: a numbered line where it meets the margin. frame: NW, NE, SE, SW of the map. km: what the corner boxes print, west and south negative; never used in the fit."""
import json, sys
import numpy as np
import degree_lines as D
SHEETS = {
 "Thakhek": ("0bde07b3", "1st", [("lon", 113.8, 929, 297), ("lon", 114.0, 2035, 297), ("lon", 114.2, 3138, 300), ("lat", 19.4, 146, 879), ("lat", 19.2, 140, 2032), ("lat", 19.0, 150, 3181)], [(187, 317), (3223, 330), (3203, 3218), (170, 3210)], {"NW": (-112.5, 50), "NE": (-75, 50), "SE": (-75, 0), "SW": (-112.5, 0)}),
 "Ron (W)": ("130371ca", "1st", [("lon", 115.0, 977, 266), ("lon", 115.2, 2083, 276), ("lon", 115.2, 2116, 3237), ("lat", 20.0, 3152, 315)], [(120, 320), (3149, 288), (3174, 3196), (145, 3228)], {}),
 "Kralanh (W)": ("3f82b037", "1st", [("lon", 112.0, 625, 323), ("lon", 112.2, 1716, 323), ("lat", 15.4, 144, 627), ("lat", 15.2, 136, 1743), ("lat", 15.0, 138, 2860)], [(161, 268), (2272, 260), (2275, 3071), (163, 3076)], {"NW": (-300, -350), "SW": (-300, -400)}),
 "Cao-Bang (W)": ("43b6937f", "1st", [("lon", 115.2, 1202, 240), ("lon", 115.4, 2244, 240), ("lat", 25.4, 132, 1128), ("lat", 25.2, 144, 2246)], [(162, 266), (2273, 266), (2269, 3242), (158, 3240)], {"NW": (0, 650), "SW": (0, 600)}),
 "Ban Sot (E)": ("46410e03", "1st", [("lon", 113.2, 1079, 3098), ("lon", 113.4, 2173, 215), ("lat", 20.4, 184, 813), ("lat", 20.2, 200, 1930), ("lat", 20.0, 185, 3051)], [(184, 269), (2292, 267), (2293, 3075), (185, 3077)], {"NW": (-187.5, 150), "NE": (-150, 150), "SE": (-150, 100), "SW": (-187.5, 100)}),
 "Quang Ngai": ("49717028", "1st", [("lon", 118.0, 239, 252), ("lon", 118.2, 1327, 250), ("lon", 118.4, 2415, 250), ("lat", 16.8, 3124, 1191), ("lat", 16.6, 3126, 2311)], [(239, 273), (3106, 271), (3108, 3087), (280, 3091)], {"NE": (341, -200), "SE": (341, -250)}),
 "Cao-Bang (E)": ("9b425ee7", "1st", [("lon", 115.6, 1137, 234), ("lon", 115.8, 2174, 230), ("lat", 25.4, 2265, 1106), ("lat", 25.2, 2267, 2226)], [(135, 255), (2241, 248), (2238, 3227), (130, 3227)], {"NE": (75, 650), "SE": (75, 600)}),
 "Kompong Thom (W)": ("a2104ba5", "1st", [("lon", 113.6, 1056, 218), ("lon", 113.8, 2153, 200), ("lat", 14.4, 284, 661), ("lat", 14.2, 281, 1780), ("lat", 14.0, 120, 2898)], [(306, 242), (2412, 244), (2405, 3051), (142, 3052)], {"NW": (-150, -450)}),
 "Vientiane Ban Keun": ("d1704060", "1st", [("lon", 111.4, 1238, 311), ("lon", 111.6, 2297, 311), ("lat", 20.4, 104, 1467), ("lat", 20.2, 106, 2584), ("lat", 20.0, 168, 3703), ("lon", 111.2, 181, 290), ("lon", 111.2, 100, 4968), ("lon", 111.8, 3358, 290), ("lon", 111.8, 3299, 4965), ("lat", 19.8, 70, 4827), ("lat", 19.8, 3598, 4873), ("lat", 20.6, 65, 346), ("lat", 20.6, 3590, 395)], [(70, 298), (3587, 299), (3598, 4963), (77, 4967)], {}),
 "Bac-Kan (W)": ("287d7a08", "2nd", [("lon", 114.2, 203, 281), ("lon", 114.4, 1238, 313), ("lat", 25.0, 130, 441), ("lat", 24.8, 117, 1564), ("lat", 24.6, 124, 2687)], [(148, 323), (2248, 325), (2249, 3139), (149, 3137)], {"NW": (-75, 600), "NE": (-37.5, 600), "SE": (-37.5, 550), "SW": (-75, 550)}),
 "Than-Poun (W)": ("3b2b62bb", "2nd", [("lon", 116.8, 1138, 308), ("lon", 117.0, 2178, 319), ("lat", 24.4, 153, 989), ("lat", 24.2, 150, 2111)], [(175, 342), (2276, 332), (2282, 3157), (180, 3159)], {"NW": (150, 550), "NE": (187.5, 550), "SE": (187.5, 500), "SW": (150, 500)}),
 "Luân Châu": ("c4963daf", "2nd", [("lon", 111.8, 292, 307), ("lon", 112.0, 1334, 304), ("lon", 112.2, 2377, 304), ("lat", 24.5, 4349, 341), ("lat", 24.3, 145, 1420), ("lat", 24.0, 150, 3097)], [(141, 310), (4349, 295), (4361, 3102), (148, 3113)], {}),
}


def main():
    out = {}
    for name, (p, e, marks, frame, print_km) in SHEETS.items():
        i = next(k for k in D.NAME if k.startswith(p)); g, full = D.picture(i); A, miss = D.rough(marks, top=None if name in ("Vientiane Ban Keun", "Ron (W)") else frame[:2]); F = np.array(frame, float); box = [*F.min(0), *F.max(0)]
        r = {"sheet": i, "edition": e, "rough_miss_m": [round(float(x) * .9 * 1.11) for x in miss]}
        if name != "Luân Châu":
            A, info = D.place(g, A, box, F); r.update(info, **D.verdict(A, info, full))
        c = D.to_km(A, F); r["corners_km"] = {k: [round(float(x), 2) for x in q] for k, q in zip(("NW", "NE", "SE", "SW"), c)}; r["against_printed_km"] = {k: round(float(np.hypot(*(np.array(r["corners_km"][k]) - v))), 2) for k, v in print_km.items()}
        r["affine_half_px_to_km"] = A.tolist(); r["full"] = full; out[name] = r
        print("\n" + name, "| rough", r["rough_miss_m"], "|", {k: r.get(k) for k in ("accepted", "why", "m_per_px", "lines", "miss_median_m", "left_out_m")}, "\n   corners", r["corners_km"], "\n   off the printed km", r["against_printed_km"], flush=True)
    (D.OUT / "left.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__": main()
