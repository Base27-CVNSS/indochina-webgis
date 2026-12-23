import json, sys, numpy as np
sys.path.insert(0, "scripts/placement")
import auto_match as M
D = json.load(open("/private/tmp/claude-501/s/588801336522/scratchpad/dl3/match2-prep.json")); out = {}
for name, res in D.items():
    for label, r in res.items():
        q = r["q"]; M.SCALE[0] = q["pic_scale"]; f = M.fit(r["s"], r["g"]); d = None
        if f.get("affine"):
            A = np.array(r["affine_lines"]); d = []
            for p in r["frame"]:
                k1 = np.array(p) @ A[:, :2].T + A[:, 2]; k2 = np.array(M.to_km(q, f["affine"], np.array(p) * 2.1)); d.append(round(1000 * float(np.hypot(*(k1 - k2)))))
        out[f"{name} | {label}"] = {k: f.get(k) for k in ("accepted", "inliers", "spread", "median_m", "m_per_px")} | {"corners_vs_lines_m": d, "sheets": r["sheets"]}
        print(name, "|", label, out[f"{name} | {label}"], flush=True)
json.dump(out, open("/private/tmp/claude-501/s/588801336522/scratchpad/dl3/match2.json", "w"), indent=1)
