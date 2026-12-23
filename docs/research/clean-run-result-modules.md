# Result: the clean run on the modules (20 Dec 2026, scored once)

**Both marks met.** Run `modules-2026-12-20-a`, commit `8612e4b6`, plan and marks in `clean-run-plan-modules.md`.

| | Mark | Result |
|---|---|---|
| Placed without a person | at least 455 of 566 | **488 (86.2%)** |
| Within 100 m of the reference run, of the sheets placed in both | at least 99% | **465 of 466 (99.8%)** |

| Edge (checked by Tuệ) | Sheets | Placed | Scored against the reference | Within 100 m |
|---|---|---|---|---|
| single | 228 | 213 (93%) | 212 | 212 |
| double | 333 | 275 (83%) | 254 | 253 |
| odd | 5 | 0 | 0 | |
| all | 566 | 488 | 466 | 465 |

The one sheet over: Pak-Hin-Boun (E), double, 114 m, its NW corner (known before the run). 22 placed sheets have no reference and are not scored.

**The reference was corrected before the run.** Blind clicks put 6 corners on 5 double sheets right. Against the uncorrected reference it is 460 of 466 = 98.7%, which would miss the mark.

## Why 78 sheets went to a person (first reason given)
| Edge | Reason | Sheets |
|---|---|---|
| single | S12 ticks vs catalogue | 4 |
| single | S3 corner declined | 4 |
| single | S20 ticks vs frame | 3 |
| single | S7 catalogue mismatch | 2 |
| single | S10 opposite sides | 2 |
| double | S10 opposite sides | 13 |
| double | S20 ticks vs frame | 10 |
| double | S3 corner declined | 9 |
| double | S22 frame line runs past the corner | 8 |
| double | S12 ticks vs catalogue | 7 |
| double | S23 numbers do not make a frame of this shape | 5 |
| double | S23 print and catalogue differ | 3 |
| double | S21 corner vs km box | 2 |
| double | S8 scan cut | 1 |
| odd | no method for this edge | 3 |
| odd | S23 the print leaves a choice | 1 |
| odd | S3 corner declined | 1 |

## The run
- 69 minutes on the laptop (M-series, 8 GB), four workers, 19:18 to 20:26. Nothing downloaded, no error, no step repeated.
- All 566 decisions are the same as those of the separate module runs made while building.
- Every file it read is logged. Read from outside its folder: the models, the catalogue's cells, the catalogue's record boxes, the scan scale, the sheet list, the letter shapes, and one saved file per sheet for the first rough corners. Those last hold the same corners as the ones this run worked out (largest difference 0.002 px); only the scale step reads them.

## What it does not show
- **Not a blind accuracy figure.** The methods were built on these sheets. The only test on sheets set aside, 43 double ones, fails as written (1 of 33 over 100 m; `double-print-build.md`).
- **Agreement, not truth.** The reference run reads the same print, so both can be wrong together.
- Wrong origin and displaced content are not checked sheet by sheet.

Files: `work/placement/runs/modules-2026-12-20-a/` (`sheets.tsv` one line per sheet, `score.txt`, `log.txt`, settings). The full results (31 MB) stay on the laptop.
