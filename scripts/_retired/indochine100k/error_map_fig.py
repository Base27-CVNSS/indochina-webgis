"""Figures and follow-up numbers for docs/research/error-map.md (development, after the score).
  PYTHONPATH=work/placement:scripts/indochine100k:scripts/placement python3 scripts/indochine100k/error_map_fig.py"""
import json
import numpy as np, geopandas as gpd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from scipy.stats import spearmanr
import error_map as E
A, B, RT, L, R = E.A, E.B, E.RT, E.L, E.R

def main():
    S = E.load(); off = json.loads((R / "river-check/bend/offsets.json").read_text())
    win = {s: [(np.array(w["at"]), np.array(w["rivers"])) for w in ws if w["rivers"]] for s, ws in off.items()}
    size = {s: float(np.median([np.hypot(*v) for _, v in w])) for s, w in win.items() if len(w) >= 3}
    cls = lambda v: 0 if v <= 200 else 1 if v <= 400 else 2 if v <= 600 else 3
    tab = {}
    for (ed, s), v in S.items():
        if ed == "2nd" and v["rand"]: tab.setdefault(cls(size[s]) if s in size else "none", []).append(np.exp(v["y"]))
    n = {c: sum(cls(v) == c for v in size.values()) for c in range(4)}
    print("river class: public sheets, scored, measured median, over 600", {c: (n.get(c, 337 - len(size)), len(m), round(float(np.median(m))), int(sum(x > 600 for x in m))) for c, m in sorted(tab.items(), key=str)})
    rows = []                                          # each measured point against the nearest river window of its sheet (within 6 km)
    for (ed, s), v in S.items():
        if ed != "2nd" or not v["rand"] or not win.get(s): continue
        for a, e in zip(v["at"], v["e"]):
            d = [np.hypot(*(w - a)) for w, _ in win[s]]; i = int(np.argmin(d))
            if d[i] <= 6000: rows.append((np.hypot(*e), np.hypot(*win[s][i][1]), np.hypot(*(np.array(e) - win[s][i][1])), np.dot(e, win[s][i][1]) / (np.hypot(*e) * np.hypot(*win[s][i][1]) + 1e-9)))
    r = np.array(rows); big = r[:, 0] > 600
    print("points", len(r), "rank of size", round(float(spearmanr(r[:, 0], r[:, 1])[0]), 2), "| points over 600:", int(big.sum()), "window arrow within 45 deg:", int((r[big, 3] > .707).sum()))
    cells = {}                                         # 15 km cells: median river offset, drawn as an arrow only where windows agree
    for s, w in win.items():
        for a, o in w: cells.setdefault(tuple((a // 15000).astype(int)), []).append((a, o))
    arrow, mess = [], []
    for c in cells.values():
        if len(c) < 3: continue
        o = np.array([x[1] for x in c]); m = np.median(o, 0); at = np.mean([x[0] for x in c], 0)
        (arrow if np.median(np.hypot(*(o - m).T)) <= 300 else mess).append((at, m))
    print("15 km cells: windows agree", len(arrow), "disagree", len(mess))
    f, ax = plt.subplots(1, 2, figsize=(11, 9)); plt.rcParams.update({"font.family": "Arial"}); col = ["#d9ead3", "#ffe599", "#f6b26b", "#cc4125"]
    ne = gpd.read_file("~/Work/Data/natural-earth/ne_50m_admin_0_countries.zip"); ne = ne[ne["ADMIN"].isin(["Vietnam", "Laos", "Cambodia", "Thailand", "China"])]
    lines = [np.array(RT.bonne(np.array(q.coords)[:, :2])) / 1e3 for g in ne.geometry for pg in getattr(g, "geoms", [g]) for q in [pg.exterior] if g is not None and pg.intersects(__import__("shapely").box(99, 7, 111, 25))]
    for a in ax: a.set_aspect("equal"); a.axis("off")
    frame = lambda s: B.warp(L["2nd"]["ann"][s])(np.array(corners(L["2nd"]["ann"][s]), float))
    for (ed, s) in A.pub:
        if ed != "2nd": continue
        q = RT.bonne(frame(s)) / 1e3; m = q.mean(0); q = q[np.argsort(np.arctan2(*(q - m).T))]
        ax[0].add_patch(Polygon(q, fc=col[cls(size[s])] if s in size else "#e2e2e2", ec="white", lw=.4)); ax[1].add_patch(Polygon(q, fc="#f4f4f4", ec="#dcdcdc", lw=.4))
    for (ed, s), v in S.items():
        if ed != "2nd": continue
        x, y = np.array(v["c"]) / 1e3; m = np.exp(v["y"]); ax[0].plot(x, y, "o", ms=4.2, mfc=col[cls(m)], mec="k", mew=.6)
    far = lambda at, m: (lambda nb: len(nb) < 2 or np.hypot(*(np.median(nb, 0) - m)) > 1000)([n for b, n in arrow if 0 < np.hypot(*(b - at)) < 25000])
    lone = [(at, m) for at, m in arrow if np.hypot(*m) > 600 and far(at, m)]; print("lone large arrows shown as a cross", len(lone)); mess += lone; ids = {id(m) for _, m in lone}; arrow = [x for x in arrow if id(x[1]) not in ids]
    k = 25 / 1000                                      # 1 km of error drawn as 25 km: today's place minus drawn place, as Figure 4 runs computed -> measured
    for at, m in mess: ax[1].plot(*(at / 1e3), "x", color="#b0b0b0", ms=3, mew=.7)
    for at, m in arrow:
        c = cls(np.hypot(*m))
        if c == 0: ax[1].plot(*(at / 1e3), "o", ms=1.6, color="#b9cdb2", mew=0); continue
        ax[1].annotate("", (at / 1e3 - m * k), at / 1e3, arrowprops=dict(arrowstyle="-|>", lw=.7, color=["#8a9a86", "#b08900", "#d9711c", "#b01c0c"][c], mutation_scale=5, shrinkA=0, shrinkB=0))
    for (ed, s), v in S.items():
        if ed != "2nd": continue
        for p, e in zip(v["at"], v["e"]):
            if np.hypot(*e) <= 2500: ax[1].annotate("", (np.array(p) / 1e3 - np.array(e) * k), np.array(p) / 1e3, arrowprops=dict(arrowstyle="-", lw=.9, color="k", shrinkA=0, shrinkB=0))
    for a in ax:
        a.autoscale_view(); lim = a.get_xlim(), a.get_ylim()
        for q in lines: a.plot(*q.T, color="#555", lw=.7, zorder=5)
        a.set_xlim(*lim[0]); a.set_ylim(*lim[1])
    ax[1].set_xlim(ax[0].get_xlim()); ax[1].set_ylim(ax[0].get_ylim())
    ax[0].set_title("Estimated error of each sheet, from rivers\n(dots: sheets measured on the ground)", loc="left", fontsize=10.5, weight="bold"); ax[1].set_title("Which way the drawing is off, every 15 km\n(colored arrows: rivers; black lines: ground points)", loc="left", fontsize=11, weight="bold")
    for c, t in zip(col + ["#e2e2e2"], ("up to 200 m", "200-400 m", "400-600 m", "over 600 m", "too few rivers to tell")): ax[0].plot([], [], "s", color=c, label=t, ms=9)
    ax[0].legend(loc="lower left", fontsize=9, frameon=False); X = ax[1].get_xlim()[0] + 60; Y = ax[1].get_ylim()[0] + 60
    ax[1].plot([X, X + 25], [Y, Y], "k", lw=2); ax[1].text(X, Y + 8, "1 km of error", fontsize=9); ax[1].plot([X], [Y + 45], "x", color="#909090", ms=5); ax[1].text(X + 12, Y + 45, "rivers give no clear answer", va="center", fontsize=9)
    f.tight_layout(); f.savefig(R / "error-map.png", dpi=170, bbox_inches="tight")

def corners(ann):
    import re
    s = ann["items"][0]["target"]["selector"]["value"]; n = re.findall(r"(-?[\d.]+)[ ,]+(-?[\d.]+)", s[s.index("points"):]); return [(float(a), float(b)) for a, b in n]

if __name__ == "__main__": main()
