# Precise but not accurate: Automated georeferencing of the 1:100,000 map series of Indochina and its positional error: data and code

Version 1.0.0. Lê Quang Tuệ, Vietnam Map Archive (<https://maparchive.vn>), ORCID 0009-0006-5863-6011. DOI: <https://doi.org/10.5281/zenodo.25566719>.

The positions of 579 sheets of the French 1:100,000 map of Indochina, the measured error of 472 of them, and the code and records that give the numbers of the paper.

## Start here
| Path | Holds |
|---|---|
| `paper/preprint.pdf` | the paper with its supplement: a preprint, not peer reviewed, submitted to EarthArXiv on 23 December 2026 (CC BY 4.0); added after version 1.0.0, so it is not in the Zenodo files |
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
Python 3.14, `pip install -r requirements.txt`. Unpack `scans-reduced.zip` (from <https://doi.org/10.5281/zenodo.25566719>) over this folder; most figures need it. Then:

    VMA_MAIN=$PWD/main OLD_MAIN=$PWD/main NATURAL_EARTH=$PWD/basemap/ne_50m_admin_0_countries.zip scripts/placement/paper_numbers.sh

**Not included:** the full tile images of the scans, the elevation model and the OpenStreetMap extract. Placing the sheets again from the scans, or reading the rivers and relief again, needs them; their recorded results are here. Some scripts under `scripts/` name folders of the author's computer; they are kept as a record of what was run.

## Licenses
- Code: MIT (`LICENSE`).
- Positions, measurements, check points, tables and notes: CC BY 4.0. Credit: Lê Quang Tuệ, Vietnam Map Archive.
- Reduced scans (`scans-reduced.zip`): Institut national de l'information géographique et forestière (IGN), through Nakala, CC BY 4.0; reduced in size.
- `work/indochine-100k/river-check/`: rivers from OpenStreetMap (© OpenStreetMap contributors), Open Database License; `water.gpkg` holds only the rivers near the details of Figures 1 and 5.
- `main/work/indochine-100k/dem-glo30/all.vrt` (a GeoTIFF, one small window): Copernicus DEM GLO-30, © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA; all rights reserved.
- `basemap/`: Natural Earth, public domain.

Built from commit `60120ba3cee8d10f2fade931aed472ef632331fc` of the working repository. An AI assistant (Claude, Anthropic) wrote the code under the author's direction.
