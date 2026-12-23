"""Build the deposit of the placement paper: what its numbers rest on, and no more. Local only; nothing is uploaded.
  python3 scripts/placement/build_release.py [--with-paper]      from the repo root, everything committed
Writes release/indochina-100k/ (for GitHub, and zipped for Zenodo) and release/scans-reduced.zip (Zenodo only).
work/placement/release-files.tsv lists every file that paper_numbers.sh opened (traced on 23 December 2026); code comes from the last commit."""
import csv, hashlib, json, shutil, subprocess, sys, zipfile
from pathlib import Path
REPO = Path.cwd(); OUT = REPO / "release/indochina-100k"; MAIN = Path.home() / "Work/Projects/vma-fresh-run/main"; J = "docs/paper-placement/journal"; PAPER = "--with-paper" in sys.argv; VERSION = "1.0.0"; DOI = "10.5281/zenodo.25566719"
CODE = ["work/placement/vma_place", "work/placement/score", "work/placement/inputs", "work/placement/models", "work/core", "scripts/placement", "scripts/indochine100k", "scripts/_retired/indochine100k", "docs/research", "LICENSE",
        *(f"{J}/{f}" for f in ("fig1.py", "fig2.py", "fig_checks.py", "fig_map.py", "fig_series.py", "fig_sheets.py", "fig_spread.py", "ground_points.py", "map_scale.py", "region.py", "results_numbers.py", "sources.py"))]
TEXT = [f"{J}/{f}" for f in ("manuscript.md", "supplement.md", "must-say.tsv", "check_text.py", "build.py", "tables.lua")] + ["docs/paper-placement/review-2026-12-22-r15/checks.py", "docs/paper-placement/review-2026-12-22-r15/checks_supplement.py"]
WINDOWS = [(106.8, 20.62, 107.3, 20.92), (107.6, 11.68, 108.1, 11.98), (108.44, 14.25, 108.54, 14.35)]          # lon/lat around the details of Figures 1 and 5; the elevation model is cut to HILLS
HILLS = (103.75, 20.49, 103.94, 20.65)
OUTSIDE = ("allmaps-series-note", "framework-", "-lit", "related-work", "literature")          # notes on other people's work: not part of the study's record
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
picture = lambda r: r.endswith((".jpg", ".png")) and not r.startswith("docs/")

def main():
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, check=True).stdout
    names = CODE + (TEXT if PAPER else []); assert not git("status", "--porcelain", "--untracked-files=no", "--", *names).strip(), "commit first"
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True); subprocess.run(["tar", "-x", "-C", str(OUT)], input=git("archive", "HEAD", *names), check=True)
    for p in [*OUT.rglob("*.pyc"), *OUT.rglob(".gitignore"), *(p for p in (OUT / "docs/research").iterdir() if any(x in p.name for x in OUTSIDE))]: shutil.rmtree(p) if p.is_dir() else p.unlink()
    pics = []
    for line in (REPO / "work/placement/release-files.tsv").read_text().split("\n"):
        if not line: continue
        root, r = line.split("\t"); a = (REPO if root == "repo" else MAIN) / r; d = OUT / ("" if root == "repo" else "main") / r
        if any(r == t or r.startswith("docs/paper-placement/review") for t in TEXT) and not PAPER: continue
        if picture(r): pics.append(r)
        elif not d.exists(): d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(a, d)
    (OUT / f"{J}/figures").mkdir(exist_ok=True); (OUT / "basemap").mkdir(); shutil.copy2(Path.home() / "Work/Data/natural-earth/ne_50m_admin_0_countries.zip", OUT / "basemap")
    import geopandas as gpd, pandas as pd
    g = pd.concat([gpd.read_file(REPO / "work/indochine-100k/river-check/water.gpkg", bbox=w, columns=[]) for w in WINDOWS]); g.to_file(OUT / "work/indochine-100k/river-check/water.gpkg", driver="GPKG")
    import rasterio; from rasterio.windows import from_bounds
    with rasterio.open(Path.home() / "Work/Projects/vietnam-map-archive/work/indochine-100k/dem-glo30/all.vrt") as f:
        w = from_bounds(*HILLS, f.transform).round_offsets().round_lengths(); e = f.read(1, window=w); d = OUT / "main/work/indochine-100k/dem-glo30"; d.mkdir(parents=True)
        with rasterio.open(d / "all.vrt", "w", driver="GTiff", height=e.shape[0], width=e.shape[1], count=1, dtype=e.dtype, crs=f.crs, transform=f.window_transform(w), compress="deflate") as g: g.write(e, 1)
    for p in OUT.rglob("*"):          # folders of the author's computer, out of the records
        if p.suffix in (".json", ".py", ".md", ".sh", ".mjs", ".tsv", ".csv", ".txt") and "/Users/" in (t := p.read_text()):
            p.write_text(t.replace(f"{REPO}/", "").replace(f"{Path.home()}/", "~/"))
    results(OUT / "results"); front(git("rev-parse", "HEAD").decode().strip())
    scans, new = OUT.parent / "scans-reduced.zip", OUT.parent / "scans-new.zip"          # the file on Zenodo is replaced only if its content changed
    with zipfile.ZipFile(new, "w", zipfile.ZIP_STORED) as z:
        z.write(REPO / "LICENSE", "indochina-100k/LICENSE-code"); [z.write(REPO / r, f"indochina-100k/{r}") for r in sorted(set(pics))]
    if scans.exists() and sha(scans) == sha(new): new.unlink()
    else: new.replace(scans); print("scans-reduced.zip CHANGED")
    F = sorted(p for p in OUT.rglob("*") if p.is_file()); (OUT / "SHA256SUMS").write_text("".join(f"{sha(p)}  {p.relative_to(OUT)}\n" for p in F))
    print(len(F), "files", round(sum(p.stat().st_size for p in F) / 1e6), "MB;", len(set(pics)), "pictures", round((OUT.parent / "scans-reduced.zip").stat().st_size / 1e6), "MB")

def results(d):
    """One row per sheet, its position as a Georeference Annotation, and every check point."""
    (d / "annotations").mkdir(parents=True); M = json.loads((REPO / "work/placement/score/final-measure/measure.json").read_text()); un = set(json.loads((REPO / f"{J}/sources.json").read_text())["not settled"])
    T = {r["sheet"]: r for r in csv.DictReader((REPO / f"{J}/ground-points.tsv").open(), delimiter="\t")}; K = json.loads((REPO / "work/margin-sources-580/classes-ocr.json").read_text()); SITE = {r["id"]: r["status"] for e in ("1st", "2nd") for r in json.loads((Path.home() / "Work/Projects/vma-snapshots/261223-100k-live-before-final-shift.json").read_text())[e]["rows"]}; r0 = lambda v: "" if v in ("", None) else round(float(v)); rows = []
    for s, m in sorted(M["sheets"].items()):
        shutil.copy2(REPO / f"work/placement/publish-final/new/{s}.json", d / "annotations"); t = T[s]; v = m.get("net") or ["", ""]
        rows.append(dict(sheet=s, name=t["name"], edition=m["edition"], edge=m["edge"], placed="automatic" if m["automatic"] else "with operator input", measured=m["measured"], error_m=r0(m.get("error_m")), east_m=r0(v[0]), north_m=r0(v[1]), readings=m["readings"], supported=m["supported"],
                         check_point_error_m=r0(t["error_m"]), check_points_settled="" if not t["error_m"] or m["measured"] else s not in un, source_kind=K[s]["kind"], photograph_dates={"new": "1952-1954", "old": "1945-1950", "both": "both"}.get(K[s]["dates"], "") if not K[s]["kind"].startswith("survey") else "", on_site=SITE[s], annotation=f"annotations/{s}.json"))
    with (d / "sheets.csv").open("w", newline="") as f: w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    assert len(rows) == 579 and sum(r["placed"] == "automatic" for r in rows) == 533 and sum(r["measured"] for r in rows) == 472
    (d / "summary.json").write_text(json.dumps(M["summary"], indent=1))

def front(head):
    title = "Precise but not accurate: Automated georeferencing of the 1:100,000 map series of Indochina and its positional error: data and code"
    (OUT / "README.md").write_text(f"""# {title}

Version {VERSION}. Lê Quang Tuệ, Vietnam Map Archive (<https://maparchive.vn>), ORCID 0009-0006-5863-6011. DOI: <https://doi.org/{DOI}>.

The positions of 579 sheets of the French 1:100,000 map of Indochina, the measured error of 472 of them, and the code and records that give the numbers of the paper.

## Start here
| Path | Holds |
|---|---|
| `results/sheets.csv` | one row per sheet: how it was placed, its measured error, its check points, how it was drawn |
| `results/annotations/` | the position of each sheet as a Georeference Annotation (opens in Allmaps); the shift of 505 m east and 13 m south is applied |
| `results/summary.json` | the series: shift, typical error, tests |
| `work/placement/runs/modules-2026-12-23-a/` | what each step of the final run answered for each sheet |
| `work/placement/score/final-measure/` | the readings by rivers and relief, and the scoring |
| `work/indochine-100k/blind-*/` | the draws and the check points of the blind tests |
| `docs/research/` | the rules and results of the tests, as written at the time |
| `work/placement/vma_place/`, `work/placement/models/` | the pipeline and its networks |

Columns of `sheets.csv`: `error_m` is the median length of the supported offsets after the shift; `east_m`, `north_m` their mean; `check_point_error_m` the median at points located by hand, by one person; `check_points_settled` is given for sheets measured by hand only, and is false where the points lie more than 600 m apart. `on_site` is `public` or `draft` at maparchive.vn on 23 December 2026. Names are as cataloged. Errors are relative to OpenStreetMap waterways and Copernicus GLO-30.

## Rebuild the numbers and figures (about one minute, no download)
Python 3.14, `pip install -r requirements.txt`. Unpack `scans-reduced.zip` (from <https://doi.org/{DOI}>) over this folder; most figures need it. Then:

    VMA_MAIN=$PWD/main OLD_MAIN=$PWD/main NATURAL_EARTH=$PWD/basemap/ne_50m_admin_0_countries.zip scripts/placement/paper_numbers.sh

**Not included:** the full tile images of the scans, the elevation model and the OpenStreetMap extract. Placing the sheets again from the scans, or reading the rivers and relief again, needs them; their recorded results are here. Some scripts under `scripts/` name folders of the author's computer; they are kept as a record of what was run.

## Licenses
- Code: MIT (`LICENSE`).
- Positions, measurements, check points, tables and notes: CC BY 4.0. Credit: Lê Quang Tuệ, Vietnam Map Archive.
- Reduced scans (`scans-reduced.zip`): Institut national de l'information géographique et forestière (IGN), through Nakala, CC BY 4.0; reduced in size.
- `work/indochine-100k/river-check/`: rivers from OpenStreetMap (© OpenStreetMap contributors), Open Database License; `water.gpkg` holds only the rivers near the details of Figures 1 and 5.
- `main/work/indochine-100k/dem-glo30/all.vrt` (a GeoTIFF, one small window): Copernicus DEM GLO-30, © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved.
- `basemap/`: Natural Earth, public domain.

Built from commit `{head}` of the working repository. An AI assistant (Claude, Anthropic) wrote the code under the author's direction.
""")
    (OUT / "CITATION.cff").write_text(f"""cff-version: 1.2.0
message: If you use these data or this code, please cite them as below.
title: "{title}"
type: dataset
version: {VERSION}
doi: {DOI}
repository-code: https://github.com/lqtue/indochina-100k
date-released: 2026-12-23
authors:
  - family-names: Lê
    given-names: Quang Tuệ
    affiliation: Vietnam Map Archive
    orcid: https://orcid.org/0009-0006-5863-6011
license: [CC-BY-4.0, MIT]
""")
    (OUT / "requirements.txt").write_text("".join(f"{l}\n" for l in subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True).split("\n") if l.split("==")[0].lower() in ("numpy", "scipy", "pillow", "matplotlib", "pyproj", "geopandas", "shapely", "pyogrio", "pandas", "rasterio")))

if __name__ == "__main__": main()
