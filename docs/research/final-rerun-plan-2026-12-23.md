# The last rerun for the paper: plan and marks (written before the run, 22 Dec 2026, night)

**Why.** Round 15 (M1): the paper's placement counts come from the run on 566 records plus a trial on the 14 added, not from one run. This rerun makes them one run of committed code.

**Run.** `VMA_MAIN=~/Work/Projects/vma-fresh-run/main caffeinate -i scripts/placement/final_rerun.sh` (preflight alone: add `--check`). Every step on all 580 records from an empty folder (`clean_run.sh`), from the saved scans and the local tile cache, nothing downloaded; then the comparison with the trial, the automatic measure again, the per-sheet table, the two figures that use the measure, the text check and the number check. About 2 h in all on the laptop.

| Mark | Line |
|---|---|
| Finishes with no error and no sheet waiting | yes |
| Placed automatically | 533 expected; **the run's number is reported, whatever it is** |
| Same answers as the trial (`same_as.py`: sheets.tsv, every verdict, second look, line check) | every difference listed with its cause |
| Automatic measure, `score.json` | the same 473 measured, median 108 m, 32 over 600 m; any change listed |
| Paper numbers (`checks.py`) | 15 of 15 found as computed |

**Not in this rerun.** The 47 placed with help keep their recorded answers (runs a, f and `work/placement/answers/`); the 5 placed last keep their measure (`measure5.json`); the hand check points are not made again. The measure is run on the published positions; step 2 shows whether the run reproduces them. The offsets on the printed origin stay derived (measured offset plus the shift), as Section 4.2 now says.

**What it cannot show.** The rules were written with these sheets in view: one run shows the code gives the result in one go, not that it holds on unseen sheets.
