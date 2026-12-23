"""Do neighbouring sheets share their offset? Rule fixed before the run: for each sheet in a band, cosine between its offset and the mean offset of its measured neighbours
(same edition, centres within 60 km); mean over the band; p from 2,000 permutations of offsets among measured sheets of the same edition."""
import json, types, numpy as np
from pathlib import Path
from pyproj import Transformer
SC = Path("work/placement/score/auto-measure"); S = json.loads((SC / "stats.json").read_text()); A = S["auto"]
am = json.loads((SC / "score.json").read_text())["base"]; am.update(json.loads((SC / "measure5.json").read_text()))
ADDED = {f.name[:36]: json.loads(f.read_text()) for f in (SC / "annotations").glob("*.ann.json")}
import csv; ED = {r["sheet"]: r["edition"] for r in csv.DictReader(open(SC / "sheets-all-581-trial.tsv"), delimiter="\t")}
TR = Transformer.from_crs(4326, "+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +ellps=clrk80ign +units=m", always_xy=True)
def ann(i):
    q = Path("work/placement/publish-tied/new") / f"{i}.json"
    if q.exists(): return json.loads(q.read_text())
    return ADDED[i]
ids = sorted(A); X = {}
for i in ids:
    c = np.array([f["geometry"]["coordinates"] for f in ann(i)["items"][0]["body"]["features"]]); X[i] = np.array(TR.transform(c[:, 0].mean(), c[:, 1].mean()))
V = {i: np.array(am[i]["vector"], float) for i in ids}
rng = np.random.default_rng(0)
for ed in ("1st", "2nd"):
    E = [i for i in ids if ED.get(i, am[i].get("edition")) == ed]; P = np.array([X[i] for i in E]); D = np.hypot(*(P[:, None] - P[None]).transpose(2, 0, 1)); nb = [(np.where((D[k] < 60000) & (D[k] > 0))[0]) for k in range(len(E))]
    VV = np.array([V[i] for i in E])
    def score(VV, band):
        s = []
        for k in band:
            if len(nb[k]) == 0: continue
            m = VV[nb[k]].mean(0); a, b = VV[k], m
            if np.hypot(*a) and np.hypot(*b): s.append(a @ b / np.hypot(*a) / np.hypot(*b))
        return np.mean(s), len(s)
    for lo, hi in ((0, 200), (200, 400), (400, 600), (600, 1e9)):
        band = [k for k, i in enumerate(E) if lo < A[i] <= hi]
        if len(band) < 3: continue
        obs, n = score(VV, band); null = [score(VV[rng.permutation(len(E))], band)[0] for _ in range(2000)]
        print(ed, f"{lo}-{hi if hi < 1e9 else 'up'} m", "sheets", n, "mean cosine with neighbours %.2f" % obs, "null %.2f" % np.mean(null), "p %.4f" % ((np.sum(np.array(null) >= obs) + 1) / 2001))
