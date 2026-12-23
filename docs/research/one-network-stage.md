# One corner network as a pipeline option (20 Dec 2026)

**Question.** Can the one corner network (`corner-unified.md`; passed blind round 4, `blind-clicks-r4.md`) run inside the pipeline as an
option, from a run's own rough corners, for both editions, with the present behaviour unchanged when it is off?
**Status.** An option for a trial. Not switched on. Round 4 earned a test on a fresh run, not a switch.

## How the option works
- **Setting.** Profile key `"corner_finder": "unified"` (absent or `"v2"` = the present finders, the default), or the flag
  `vma-place run ... --corner-finder unified`, or `VMA_CORNER_FINDER=unified`. The flag and the variable win over the profile, as `--start` does.
  When it is off nothing is added to `profile.json` and no stage changes.
- **What it swaps.** `pipeline.stages` replaces `corners-refine` (2nd edition) and `corners-model` (1st edition) with the stages
  `corners-unified-2nd` and `corners-unified-1st`. Both run `scripts/placement/corners_unified.py <edition>` with the `train` python (torch),
  one function (`infer`) for both editions. Same group (`corners`), same position, same output file and format as the stage it replaces
  (2nd: `corners-refined-all-561.json`; 1st: `corner-audit-325/model-v2/corners-all.json`), so every later stage reads what it read before.
  Each stage also writes the sheet's edge type: `corners-unified-edge-2nd.json`, `-1st.json`.
- **Input.** The 600 px windows the run already holds around its own rough corners (2nd `MW/corner-refine-561/`, 1st `W/corner-audit-325/crops/`)
  and the five fold weights `W/corner-finder/unified/folds/fold0..4.pt`. A sheet is answered by the fold that never saw it
  (`W/corner-finder/folds/rough-corners.json`, key `fold`).
- **Starting guess.** In a bare run (`make_bare_start.py`) the windows are the ones cut around the five-fold rough finder guesses, and the
  network reads the window, so it starts at those guesses: this run's own rough corners. The script checks every window origin against
  the guess (`window_origin`, the cut of `corners_fresh.py`). In `--start bare` it stops if any window is not centred on the guess.
  In a saved start the windows sit around the saved (hand-checked) corners; the script then runs, reports the count of windows off
  the rough guess, and the run is not a blind run. It reads no saved prediction (`corner-finder/unified/preds.json` is never read) and no saved corner.
- **Decline rule, unchanged.** A corner is answered when its four cuts spread at most 3 px after one recentre. A sheet whose four corners
  fail the S10 limit of the profile (`checks.S10_opposite_sides_pct`, 0.45%, opposite sides and both diagonals) is declined on all four corners.
  A declined corner has a `why` that starts `none:`, as for version 2, so it routes to a person as before (S3). Nothing is changed in `route_*`.
- **Edge type.** A label (single, double, unsure) per sheet in the edge file and the report. It does not choose the finder.
  `edge_type.py` now also takes `--windows-2nd DIR --windows-1st DIR --out FILE` to read a run's own windows; its defaults are unchanged.
- **Cache.** The new stages have their own cache entries (`corners-unified-*`). They write the same output files as the stages they replace,
  so switching the option in one folder makes the other finder's stage run again. Use a separate copy for a trial run.

### How to run it
```
# one edition, some sheets, nothing written to run data:
VMA_REPO=<repo> VMA_MAIN=<main> <MAIN>/work/ocr/.venv-train/bin/python scripts/placement/corners_unified.py 2nd \
    --sheets <sheet id> ... --windows <window dir> --out <file> --edge-out <file>
# the pipeline (a deposit-layout copy, after make_bare_start.py; ping before a full run):
vma-place run --corpus indochine-100k --start bare --corner-finder unified <run dir>
```

## Trial (rule written before running)
**Sheets (8).** From `work/indochine-100k/edge-type.json`, sorted by sheet id, the first 2 of each edition x type that exist, then the next
2nd-edition double sheets to make 8. The 1st-edition single type holds one sheet, so it gives one.
| Sheet | Edition | Type |
|---|---|---|
| 00270fcf-9db6-47a3-ab4b-a012a811cbc0 | 2nd | single |
| 00be6ac3-8fd5-4ac7-be8f-18313ba2dd2a | 2nd | single |
| 00fecb6f-b40f-4d54-b94b-27fcc0d5921c | 2nd | double |
| 0215f697-358e-4649-959a-5e1da59921a0 | 2nd | double |
| 01895e7a-033d-4263-b1b6-f582a1152802 | 1st | double |
| 03cb6e47-b2a3-4716-a972-907bc9980f11 | 1st | double |
| 46410e03-6e71-4943-bdf7-da01063b9cd4 | 1st | single |
| 03e339a6-e196-41df-a7bc-5f77491634f1 | 2nd | double (next after the first two) |

**Run.** The script alone (not the pipeline), on the windows in `corner-finder/fresh/` (cut around the five-fold rough guesses), in `--start bare`
mode, outputs to a temp folder. **Compare** each corner with `corner-finder/unified/result.json` (the saved 17 Dec predictions, which the
script does not read). **Working** means all of: (1) the stage finishes for both editions; (2) every sheet gives four corners or a clear
decline (`none:` with a reason); (3) every answered corner is within 12 px of `result.json`'s corner for it (where that file has one);
(4) seconds a sheet are reported. Declines the saved file does not have are listed, not counted as failure. Failures are reported as failures; no sheet is swapped.

## Trial result (20 Dec 2026, 8 sheets, script alone, `--start bare`, windows `corner-finder/fresh/`)
Code at commit `391b3264`. Outputs went to a temp folder (removed); no run data touched. CPU only (no GPU), one core.
- **Stage finishes:** yes, both editions. 2nd edition 5 sheets, 20 of 20 corners answered; 1st edition 3 sheets, 8 of 12 corners answered.
- **Windows off the rough guess:** 0 of 32 (the origin check passed).
- **Against `corner-finder/unified/result.json`:** all 32 corners within 0.34 px of the saved 17 Dec corner (31 within 0.03 px bar
  one at 0.34 and one at 0.24); none over 12 px. The script does not read that file, so the match comes from the same weights on the same windows.
- **Decline:** one sheet, the 1st-edition single-edge sheet `46410e03`, declined on all four corners: the four corners answered but fail the
  S10 sides check (168.57% against 0.45%), so it would go to a person. The saved file has all four corners for it too (it has no sides check).
  Not looked at; the frame of this sheet may be odd or a corner may sit on the wrong line.
- **Edge type labels:** the five 2nd-edition and three 1st-edition labels equal `edge-type.json` (read from the run's own windows).
- **Seconds a sheet:** 2nd edition 2.4 s, 1st edition 2.8 s inference (about 0.6 s model load, once an edition). Measured on 8 sheets only;
  for 566 sheets that is about 25 min on this CPU. Not a full-run figure.
- **Verdict by the rule above:** working. This shows the plumbing and the cut windows are right. It does not show the network places more
  sheets: that needs a clean run, which waits for a yes (ping before compute).
- Not tested: the stage inside `vma-place run` (no run was started); the saved-start case.
