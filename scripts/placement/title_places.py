"""Where are the places that the sheets are named after? GeoNames (CC BY 4.0, geonames.org), and the sheets of the same name in the other
list. Writes work/placement/inputs/sheet-names.json and title-places.json: {sheet: [[x, y], ...]}, km from the survey's axes; a name with many places is left out.

    VMA_MAIN=... PYTHONPATH=work/placement python3 scripts/placement/title_places.py ~/Work/Data/geonames VN LA KH"""
import json, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path
from pyproj import Transformer
from vma_place.paths import REPO, resolve
from vma_place.shape import ellipsoid, projection

MOST, APART = 3, 15          # places a name may have; km between two that count as different
IN = REPO / "work/placement/inputs"; rd = lambda p: json.loads(Path(p).read_text())


def plain(name):
    b = re.sub(r"\(.*?\)|\b(ouest|est)\b", "", (name or "").lower()).replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", b) if "a" <= c <= "z")


def apart(P):
    out = []
    for p in sorted(P):
        if not any(abs(p[0] - q[0]) < APART and abs(p[1] - q[1]) < APART for q in out): out.append(p)
    return out


if __name__ == "__main__":
    to = Transformer.from_crs(ellipsoid(), projection(False), always_xy=True); G = defaultdict(set)
    for c in sys.argv[2:]:
        for line in open(Path(sys.argv[1]).expanduser() / f"{c}.txt", encoding="utf8"):
            r = line.rstrip("\n").split("\t"); x, y = to.transform(float(r[5]), float(r[4]))
            for n in {r[1], r[2], *r[3].split(",")}:
                k = plain(n); k = next((k[len(p):] for p in ("thanhpho", "thixa", "thitran", "tinh", "huyen") if k.startswith(p) and len(k) > len(p) + 2), k)
                if len(k) >= 3: G[k].add((round(x / 1000, 1), round(y / 1000, 1)))
    names = {"1st": rd(IN / "sheet-names-1st.json")["names"], "2nd": {r["sheet"]: r["name"] for r in rd(resolve("W/grid-cells-561.json"))["rows"]}}; cells = {e: rd(IN / f"catalogue-cells-{e}.json")["cells"] for e in names}; out = {}
    for e, other in (("1st", "2nd"), ("2nd", "1st")):
        same = defaultdict(list)
        for i, n in names[other].items():
            if c := cells[other].get(i): same[plain(n)].append(((c[0] + c[1]) / 2, (c[2] + c[3]) / 2))
        for i, n in names[e].items():
            g = G.get(plain(n), set()); many = len(apart(g)) > MOST; s = same.get(plain(n), [])
            if P := ([] if many else sorted(g)) + (s if len(apart(s)) <= MOST else []): out[i] = [list(p) for p in P]
    (IN / "sheet-names.json").write_text(json.dumps({"about": "The title of every sheet in both lists", "names": {**names["1st"], **names["2nd"]}}, ensure_ascii=False, indent=0))
    (IN / "title-places.json").write_text(json.dumps({"about": "Places with the name in the sheet's title: GeoNames (CC BY 4.0) and the middle of the sheets of that name in the other list. km from the survey's axes. Made by scripts/placement/title_places.py", "places": out}, ensure_ascii=False)); print(len(out), "sheets have a place")
