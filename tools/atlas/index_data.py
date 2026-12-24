"""Build the browser index from the research release. No scan processing here."""
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

from osgeo import ogr, osr

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "atlas/data"
JOURNAL = ROOT / "docs/paper-placement/journal"
RUN = ROOT / "work/placement/runs/modules-2026-12-23-a/results"


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def save(filename, data):
    (OUT / filename).write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False, allow_nan=False), encoding="utf-8")


def catalogue_errors():
    # Table S2 and the additional case specified in fig_spread.py.
    cases = load(JOURNAL / "results-numbers.json")["misfiled"]
    cases.append(dict(name="Muong Hun Xieng Hung (W)", edition="1st",
                      catalogue=[112.5, 150, -750, -700], frame=[-375, -337.5, 500, 550]))
    src = osr.SpatialReference()
    src.ImportFromProj4("+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +ellps=clrk80ign +units=m +no_defs")
    dst = src.CloneGeogCS()
    dst.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    project = osr.CoordinateTransformation(src, dst)

    def ll(x, y):
        u, v, _ = project.TransformPoint(x * 1000, y * 1000)
        return [round(u + 505 / (111320 * math.cos(math.radians(v))), 7), round(v - 13 / 110574, 7)]

    index = {}
    for m in cases:
        a, b, c, d = m["catalogue"]
        e, f, g, h = m["frame"]
        index[(m["name"], m["edition"])] = dict(
            km=round(math.hypot(a + b - e - f, c + d - g - h) / 2, 2),
            box=[ll(a, d), ll(b, d), ll(b, c), ll(a, c)])
    return index


def sheets():
    errors = catalogue_errors()
    measured = load(ROOT / "work/placement/score/final-measure/measure.json")["sheets"]
    layouts = {r["id"]: r["layout"] for r in load(JOURNAL / "sheet-types.json")}
    with (JOURNAL / "ground-points.tsv").open(encoding="utf-8") as stream:
        checks = {r["sheet"]:r for r in csv.DictReader(stream,delimiter="\t")}
    rows = []
    with (ROOT / "results/sheets.csv").open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            key, ed = r["sheet"], r["edition"]
            ann, = load(ROOT / "results" / r["annotation"])["items"]
            img = ann["target"]["source"]
            assert img["id"] == "https://iiif.maparchive.vn/iiif/" + key
            path = ann["target"]["selector"]["value"]
            outline = [list(map(float, pair.split(","))) for pair in re.search('points="([^"]+)"', path)[1].split()]
            controls = [f["properties"]["resourceCoords"] + f["geometry"]["coordinates"] for f in ann["body"]["features"]]
            assert len(controls) == 9 and len(outline) >= 3
            m = measured[key]
            assert m["measured"] == (r["measured"] == "True")
            # Never threshold rounded sheets.csv: 200.085 m would change class.
            state = "auto" if m["measured"] else {"True": "hand", "False": "unsettled", "": "none"}[r["check_points_settled"]]
            check = int(r["check_point_error_m"]) if r["check_point_error_m"] else None
            value = m["error_m"] if state == "auto" else check if state == "hand" else None
            verdict = RUN / ed / "verdict" / (key + ".json")
            by = load(verdict)["answer"].get("by") if verdict.exists() else None
            data = dict(id=key, name=r["name"], ed=int(ed[0]), edge=r["edge"], layout=layouts[key],
                        manual=r["placed"] != "automatic", method=state, error=value, check=check,
                        before=round(m["before_m"], 2) if m["measured"] else None,
                        vector=[int(r["east_m"]), int(r["north_m"])] if m["measured"] else None,
                        readings=int(r["readings"] or 0), supported=int(r["supported"] or 0),
                        kind=r["source_kind"], photos=r["photograph_dates"], status=r["on_site"],
                        w=img["width"], h=img["height"], mask=outline, g=controls,
                        misplaced=errors.get((r["name"], ed)), evidence=by)
            if value is not None and value > 600:
                direction = m["vector"] if m["measured"] else [float(checks[key][k]) for k in ("east_m", "north_m")]
                if math.hypot(*direction) > value / 2:
                    data["direction"] = direction
            rows.append(data)
    assert len(rows) == len({r["id"] for r in rows}) == 579
    assert Counter(r["ed"] for r in rows) == {1: 219, 2: 360}
    assert Counter(r["method"] for r in rows) == dict(auto=472, hand=47, unsettled=37, none=23)
    assert sum(r["manual"] for r in rows) == 46 and sum(r["layout"] == "open" for r in rows) == 195
    assert sum(bool(r["misplaced"]) for r in rows) == 17
    assert sum(bool(r["misplaced"]) and r["manual"] for r in rows) == 10
    values = [r["error"] for r in rows if r["error"] is not None]
    assert (sum(e <= 200 for e in values), sum(200 < e <= 600 for e in values), sum(e > 600 for e in values)) == (414, 72, 33)
    assert sum(r["check"] is not None for r in rows) == 395
    save("sheets.json", rows)
    print("Validated 579 georeferences and published counts.")


def lines(source, tolerance, region):
    ds = ogr.Open(str(source))
    layer = ds.GetLayer(0)
    region_box = ogr.CreateGeometryFromWkt("POLYGON ((91 3, 120 3, 120 29, 91 29, 91 3))")
    layer.SetSpatialFilter(region_box)

    def parts(shape):
        if shape.GetGeometryCount():
            for child in shape:
                yield from parts(child)
        elif shape.GetPointCount() > 1:
            yield [[round(x, 6), round(y, 6)] for x, y, *_ in shape.GetPoints()]

    result = []
    for feature in layer:
        line = feature.GetGeometryRef()
        if region and not line.IsValid():
            line = line.MakeValid()
        geom = line.Intersection(region_box).SimplifyPreserveTopology(tolerance)
        result.extend(parts(geom))
    assert result
    return result


def geography(directory):
    def ne(name, tolerance):
        base = ROOT / "basemap" if "countries" in name else directory
        archive = base / ("ne_50m_" + name + ".zip")
        return lines("/vsizip/" + str(archive.resolve()), tolerance, True)
    save("terrain.json", dict(land=ne("admin_0_countries", .013), rivers=ne("rivers_lake_centerlines", .009),
                              lakes=ne("lakes", .008)))
    save("water.json", lines(ROOT / "work/indochine-100k/river-check/water.gpkg", .00004, False))


if __name__ == "__main__":
    import sys
    OUT.mkdir(exist_ok=True, parents=True)
    sheets()
    if len(sys.argv) > 1:
        geography(Path(sys.argv[1]))
