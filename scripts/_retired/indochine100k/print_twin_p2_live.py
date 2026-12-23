import json, sys, urllib.request, math
sys.path.insert(0, "scripts/indochine100k")
import grid_cells_561 as G
from pyproj import Transformer
FWD = Transformer.from_crs("+proj=longlat +ellps=clrk80ign +no_defs", G.BONNE, always_xy=True)
L = json.load(open("work/indochine-100k/live-compare/live.json"))
for n in ("Xieng - Khouang (W)", "Xieng - Thouang (E)"):
    r = next(x for x in L["1st"]["rows"] if x["name"] == n)
    a = json.load(urllib.request.urlopen(urllib.request.Request(r["annotation_url"], headers={"User-Agent": "vma-placement-check"})))
    ll = [f["geometry"]["coordinates"] for f in a["items"][0]["body"]["features"]]
    x, y = FWD.transform(sum(p[0] for p in ll) / len(ll), sum(p[1] for p in ll) / len(ll))
    cell = [math.floor((x / 1000 - 700) / 37.5) * 37.5, math.floor((y / 1000 - 1000) / 50) * 50]
    print(f"{n:22s} live cell {cell}  ({len(ll)} points, updated {r['updated_at'][:10]})")
