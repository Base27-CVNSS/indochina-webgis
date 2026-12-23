# The last rerun: result (23 Dec 2026)

**Question.** Does the committed code, run once on all 580 records from the saved scans, give the numbers of the paper? Plan and marks, written before: `final-rerun-plan-2026-12-23.md`.
**Answer.** Yes. 533 placed automatically; every decision, verdict and line check the same as the trial; the automatic measure gives the same 473 sheets, the same error and offset on each, the same summary and planted results; the 15 numbers checked in the text are found as computed.
**Correction (later on 23 Dec).** One input was not committed at the time: `work/indochine-100k/grid-cells-561.json`, the second edition's sheet list, with the 12 added records. A checkout of `572ad465` would run 568 records. It is committed now, and both run scripts check it; the results are not affected.

**So what.** The paper's placement counts now come from one run on all 580 records (round 15, M1). It is not a new test: the rules were written with these sheets in view.

Run `modules-2026-12-23-a`, commit `572ad465`, 4 workers, empty folder, nothing downloaded: placement 02:55–04:28 (93 min), measure and checks to 05:10.

| Mark | Result |
|---|---|
| Finishes with no error and no sheet waiting | met (third attempt; see below) |
| Placed automatically, 533 expected | 533 |
| Same answers as the trial (`same_as.py`) | `sheets.tsv` 0 rows differ; 580 of 580 verdicts the same; line check the same (306 checked: 284 agree, 0 object, 22 cannot tell); second look: one line of text differs (below) |
| Automatic measure | 473 measured, median 108 m, 32 over 600 m; per sheet: measured, error and offset the same on all 580; summary and planted results the same |
| Paper numbers (`checks.py`) | 15 of 15 (16 of 16 with the interval added after); text check no fault; Figures 1 and 7 unchanged |

**What differed.**
- Second look, Kompong Thom-type 1st-edition sheet `a2104ba5`: the NW corner's note reads "1 tiles not saved" where the trial read "4 tiles not saved" (one more tile in the cache since). Same answer: corner not taken, sheet not placed by the second look.
- Per-sheet 90% intervals in `score.json` moved on 176 values. Cause: the seeded bootstrap walked the sheets of a Python `set`, whose order of text changes in each process, so the same draws fell on other sheets. No script and no part of the paper uses these intervals. Fixed (sheets sorted, `automeasure.py`); two runs of `score` now give the same bytes, and the summary, the planted results and every sheet's error and offset are the same as before.
- Checked at the same time: the readings themselves (575 files) are identical to those of 22 Dec. The paper's "95% interval 108–124 m" for the median had no script behind it; resampling the 473 errors gives 108.2–123.7 m with any seed, so the text stands. It is now the 16th number in `checks.py` (16 of 16).
- The second-look note: tiles of that sheet were saved to the cache after the trial, so fewer are missing; the sheet's other three corners and every other sheet of the second look are the same.

**Two failed starts, both before any sheet was placed.**
1. The 14 added records had pictures but not their `.info.json` beside them in the project folder: copied from the trial; the preflight now checks both (commit `3cc0c0e3`).
2. The rough-corner step compared its answers with a file of the 566 only and stopped on a new record; and it shared the 14 out among the five networks in one list, where the trial shared them list by list (8 of the 14 got another network). Fixed to compare only shared sheets and to follow the trial's rule; the step alone then gave corners equal to the trial's on all 580 (0.0 px) (commit `572ad465`).

Files: `work/placement/runs/modules-2026-12-23-a/` (`sheets.tsv`, `same-as-trial.txt`, `paper-numbers.txt`, `neighbours.txt`); log in the session scratchpad.
