# Result: the full run on the one rule (21 Dec 2026, scored once)

Run `modules-2026-12-21-a`, commit `9d7629ec`, 4 workers, 03:00:52 to 04:27:52 (87 min). Every step ran from an empty folder on saved tiles; nothing was downloaded. Plan and marks, written before the run: `full-run-plan-2026-12-21.md`.

| Mark | Line | Result | |
|---|---|---|---|
| Finishes, no error, no sheet waiting | yes | yes | met |
| Placed without a person | reported as it comes | **517 of 566 (91.3%)** | |
| Each decision against the saved one (`recover-62-trial` over `modules-2026-12-20-a`) | every difference listed | **0 differ**: the same sheets placed, none moved over 0.5 m, the same reason on every stopped sheet | |
| Within 100 m of the corrected reference | at least 99% | **476 of 481 (98.96%)** | **missed** (by under one sheet: 477 would meet it) |

| Edge | Sheets | Placed | With a reference | Within 100 m |
|---|---|---|---|---|
| single | 228 | 222 (97%) | 213 | 213 |
| double | 333 | 294 (88%) | 267 | 263 |
| odd | 5 | 1 | 1 | 0 |
| all | 566 | 517 | 481 | 476 |

36 placed sheets have no reference and are not scored.

## The five over 100 m
| Sheet | Edge | From the reference | Known before |
|---|---|---|---|
| Phan-Rang (W) | double | 4,514 m | yes (`recover-62.md`): the sheet prints 654K,500 at its south edge and is 54.4 km high in pixels; the reference took the catalogue's 50 km |
| Phat-Diêm (E) | double | 214 m | yes, named before the replay: the reference puts its corner on the inner line, which the printed km show is the grade line |
| Phu-Gia | odd | 197 m | no. Tuệ's look puts it in the right cell; a look cannot measure metres. Its frame is 74.8 km wide by the print. Not looked into |
| Thanh-Hoa (W) | double | 132 m | yes, as Phat-Diêm (E) |
| Pak-Hin-Boun (E) | double | 114 m | yes, the one miss of the 20 Dec run (NW corner) |

**Blind check after the score (`reference-check-2026-12-21.md`):** Tuệ's clicks and readings put the reference right on Phat-Diêm (E), Thanh-Hoa (W) and Phan-Rang's south edge, which gives 478 of 481 (99.4%) against the fixed reference, reported beside the missed mark. Phu-Gia's print says 225, so the run is wrong there; Phan-Rang (W) is still 298 m off on its east edge. Both took an edge from the width in pixels.

Before that check: on four of the five the sheet speaks against the reference. That is not settled, so all five are counted as over. The 20 Dec run met the line (465 of 466) because it did not place the four sheets other than Pak-Hin-Boun.

## Why 49 sheets went to a person (first reason)
| Edge | Reason | Sheets |
|---|---|---|
| double | only the margin for the cell | 15 |
| double | shape objects | 8 |
| double | a corner not found | 9 |
| double | nothing says where it lies | 3 |
| double | the margin objects | 2 |
| double | km_box objects | 2 |
| single | a corner not found | 4 |
| single | the margin objects | 1 |
| single | the diagram objects | 1 |
| odd | a corner not found | 4 |

## Placed with help, counted apart (`with-help.tsv`)
| How | Sheets | Checked |
|---|---|---|
| Corner clicks of 20 Dec (`vma-place help`, 42 sheets clicked; the same steps and checks rerun on each clicked sheet) | **13** (single 3, double 10) | 10 have a reference: 10 within 100 m (largest Son-Tây (E), 88 m) |
| One look (`look-12.md`, second sitting) | **11** (all double) | right cell by eye, not measured in metres |
| **All** | **24** | |

**566 sheets: 517 without a person, 24 with help, 25 left.**

Two clicked sheets the run had placed (Phat-Diêm (E), Thanh-Hoa (W)) are still over 100 m with the clicks, as on 20 Dec.

## Notes
- The rule was written with these sheets in view. The full run shows the code gives 517 from the scans in one go; it is not a blind test.
- After the run I removed the run's `rough-corners.json` by mistake and rebuilt it with the run's own command: its inputs record is the same, and all 566 sheets' rough corners are within 0.003 px of the file it is built from. The run's results were made before that and are untouched.
- Score: `work/placement/score/full_run.py` (comparison and reference distance, as in `score/recover.py`); its output is `work/placement/runs/modules-2026-12-21-a/score.txt`.

## Run b: the edge snap, decision steps only (21 Dec, 10:09–10:13)
After the blind reference check, the run's fault on Phu-Gia and Phan-Rang (W) was fixed (`edge-snap-2026-12-21.md`, test met). Run `modules-2026-12-21-b`, commit `05e59455`, by `scripts/placement/stale_run.sh`: every module of the clean run, on top of run a. The store checked each of run a's results against the new code, settings and inputs; only `judge`, `edges` and `verdict` were out of date, and only they ran (4 min). Readings by commit `9d7629ec`, decisions by `05e59455`; each sheet's record names its code.

| | Run a | Run b |
|---|---|---|
| Placed without a person | 517 | **517** (single 222, double 294, odd 1) |
| Decisions that differ from run a | | 3, all on the print's lines: Phu-Gia west 225.2 → 225, Phan-Rang (W) east 337.2 → 337.5, Phan-Thiet (W) east 262.3 → 262.5 |
| Within 100 m of the corrected reference (the 99% mark) | 476 of 481, 98.96%, missed | **477 of 481, 99.2%, met** |
| Against the reference with the blind fixes of `reference-check-2026-12-21.md` | 478 of 481 | 480 of 481 (Pak-Hin-Boun (E) left) |

Still over against the reference as it stood: Phan-Rang (W) 4,504 m, Phat-Diêm (E) 214 m, Thanh-Hoa (W) 132 m, Pak-Hin-Boun (E) 114 m. The blind check put the reference right on the first three.

**Placed with help: still 24** (13 by corner clicks, 11 by one look; `modules-2026-12-21-a/with-help.tsv`). None of their frames has an edge within 0.5 km of a cell line, so the snap cannot move them; they were not run again.

**566 sheets: 517 without a person, 24 with help, 25 left.**

**What it does not show.** The snap was chosen after seeing Phu-Gia and Phan-Rang (W), and its test moved only 4 edges. The 99.2% is met after a fix made with the misses in view: report it with run a's 98.96% beside it.
