"""After error_map2.py score: the triage without clicks judged wrong (pick-three.md), and the two-edition map. Development."""
import json
import numpy as np, geopandas as gpd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from shapely.geometry import box
import error_map as E, error_map2 as E2, blind_targeted as T
from error_map_fig import corners
A, M, B, RT, L = E.A, E.M, E.B, E.RT, E.L

def main():
    wrong = {(r["ed"], r["sheet"], r["test"], r["i"]) for r in json.loads((M.ROOT / "pick-three/score.json").read_text())["rows"] if r["kind"] == "far" and r["pick"] == "sheet"}
    X = {ed: E2.estimates(ed) for ed in ("2nd", "1st")}; S = E.load(); tri = {}
    for (ed, s), v in S.items():
        if not v["rand"]: continue
        m = []
        for f in sorted(v["tests"]): m += [float(x) for i, x in enumerate(T.misses(L[ed]["ann"][s], json.loads((M.ROOT / f / "points.json").read_text())["sheets"][s]["pairs"])) if (ed, s, f, i) not in wrong]
        tri.setdefault(X[ed].get(s, {}).get("triage", "person"), []).append((ed, A.pub[ed, s], round(float(np.exp(v["y"]))), round(float(np.median(m))) if m else None, [round(x) for x in m]))
    for t, v in tri.items(): print(t, len(v), "as scored", sum(a[2] > 600 for a in v), "| without clicks judged wrong", sum(a[3] is not None and a[3] > 600 for a in v), [a for a in v if a[2] > 600])
    print("public", {ed: {t: sum(v["triage"] == t for v in X[ed].values()) for t in ("cleared", "person", "flagged")} for ed in X})
    plt.rcParams.update({"font.family": "Arial"}); col = ["#d9ead3", "#ffe599", "#f6b26b", "#cc4125"]; cls = lambda v: 0 if v <= 200 else 1 if v <= 400 else 2 if v <= 600 else 3
    ne = gpd.read_file("~/Work/Data/natural-earth/ne_50m_admin_0_countries.zip"); ne = ne[ne["ADMIN"].isin(["Vietnam", "Laos", "Cambodia", "Thailand", "China"])]
    lines = [RT.bonne(np.array(p.exterior.coords)[:, :2]) / 1e3 for g in ne.geometry for p in getattr(g, "geoms", [g]) if p.intersects(box(99, 7, 111, 25))]
    f, ax = plt.subplots(1, 2, figsize=(11, 9)); lim = None
    for a, ed, t in zip(ax, ("1st", "2nd"), ("First edition", "Second edition")):
        a.set_aspect("equal"); a.axis("off"); a.set_title(t, loc="left", fontsize=12, weight="bold")
        for (e, s) in A.pub:
            if e != ed: continue
            q = np.array(RT.bonne(B.warp(L[ed]["ann"][s])(np.array(corners(L[ed]["ann"][s]), float)))) / 1e3; m = q.mean(0); q = q[np.argsort(np.arctan2(*(q - m).T))]; r = X[ed].get(s, {})
            a.add_patch(Polygon(q, fc=col[cls(r["S"])] if r.get("S") is not None else "#e2e2e2", ec="white", lw=.4))
            if r.get("triage") == "person": a.plot(*m, "x", color="#777", ms=4, mew=.8)
        for (e, s), v in S.items():
            if e == ed and v["rand"]: a.plot(*(np.array(v["c"]) / 1e3), "o", ms=4.4, mfc=col[cls(np.exp(v["y"]))], mec="k", mew=.6, zorder=6)
        a.autoscale_view(); lim = lim or (a.get_xlim(), a.get_ylim())
    xl = [min(a.get_xlim()[0] for a in ax), max(a.get_xlim()[1] for a in ax)]; yl = [min(a.get_ylim()[0] for a in ax), max(a.get_ylim()[1] for a in ax)]
    for a in ax:
        for q in lines: a.plot(*q.T, color="#555", lw=.7, zorder=5)
        a.set_xlim(xl); a.set_ylim(yl)
    for c, t in zip(col + ["#e2e2e2"], ("up to 200 m", "200–400 m", "400–600 m", "over 600 m", "no supported reading")): ax[0].plot([], [], "s", color=c, label=t, ms=9)
    ax[0].plot([], [], "x", color="#777", label="not settled: a person looks"); ax[0].plot([], [], "o", mfc="w", mec="k", label="measured on the ground (random and group tests)"); f.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=4, fontsize=9.5, frameon=False)
    f.tight_layout(rect=(0, .07, 1, 1)); f.savefig("docs/paper-placement/figures/fig6-error-estimate.png", dpi=220, bbox_inches="tight"); f.suptitle("Error estimated from today's rivers and hills, by sheet", x=.02, ha="left", fontsize=13, weight="bold"); f.tight_layout(rect=(0, .07, 1, 1)); f.savefig("docs/research/error-map-2.png", dpi=170, bbox_inches="tight")

if __name__ == "__main__": main()
