# Placing by automatic matching (rule, 21 Dec 2026, before any code runs)

Tuệ, 21 Dec, on the hand page for the 20 left: "this is too hard to do for human". Then: "yes, build the automatic matching and test it first".

**Idea.** 14 of the 20 have a placed sheet covering the same ground, mostly the same sheet from the other list. The program finds matching points between the sheet and the placed sheets around it, the way photo stitching does, and fits the sheet from them. It needs no corner and no printed number.

**Method, fixed before the test.**
- The ground: every placed sheet (run b) reaching the window, the sheet itself left out, drawn on the survey's km grid at 32 px per km (`look_pair.on_grid`). The window is the sheet's expected cell and 25 km around it: the catalogue's cell, else the run's claim, else its title's places (as in `by-hand-20.md`).
- The sheet: its whole scan, read at a quarter of full size where saved.
- Matching: SIFT points in grey, Lowe's ratio test, then RANSAC for an affine map from scan pixels to km. Settings may be tuned on the 10 tuning sheets only, then frozen before the test.
- **The program accepts a fit** only if it has at least 30 inliers, they span at least 40% of the scan's width and height, and their median miss is at most 60 m. Otherwise it declines.

**Test, set aside before any code runs.** Sheets placed in run b with a placed sheet in the other list covering at least 80% of their frame, not among the sheets asked on any page so far. Shuffled with seed 20261234: the first 10 tune, the next 30 test. The test is run once, with settings frozen.
- **Right** = accepted, and at the run's four corner pixels the fit lies within **150 m** of the run's placement.
- **Planted:** each test sheet is also matched against ground 100 km east of its own (a window holding none of it). Accepting there is a wrong accept. Where placed sheets cover under half of the ground 100 km east (sea, or sheets not placed), the ground 100 km west is used instead, so the planted test is not won by an empty window.

**Marks (test, 30 sheets).**
- At least **27 of 30 right**.
- At most **1 of 30** accepted but over 150 m off.
- At most **1 of 30** planted windows accepted.
- **Kill:** under 24 right, or 3 or more wrong accepts in either line. Then the 14 stay with a person and no more work goes into this.

**If it passes:** the program matches the 20 left. Each accepted one is shown to Tuệ on the two-map look page with traps (the rule of `look-12.md`, second sitting). Sheets Tuệ calls "same" are placed with help: the matching places them, the look checks them. The 150 m test against the run is the measure of accuracy, not the look.

**What it cannot show.** The placed sheets around carry their own errors (within about 100 m). The test sheets are easier than the 20 left: their frames are whole and their neighbours placed.

Script: `scripts/placement/auto_match.py`. OpenCV in its own environment (`work/placement/.venv-match`), so the run's environment does not change.

## Tuning (10 sheets, 21 Dec)
Base settings: 7 of 10 right (29–131 m), 0 wrong accepts, 3 declined (Sisophon (E): spread 0.40 height; Borikhane (E): its copy in the other list is mostly blank paper; Ban Mé Thuot (W): the two copies are drawn very differently). Tried CLAHE contrast, ratio 0.85, no feature cap, RANSAC 4 px: none better, some worse (up to 1 wrong). **Frozen: the base settings, unchanged.**

## Test result (30 sheets, run once, settings frozen, 21 Dec): KILLED
**19 of 30 right** (46–143 m off the run, median about 77 m); **0 accepted wrong**; **1 of 30 planted accepted** (Battambang (W)). Under 24 right, so by the rule the method is killed: the 20 left stay with a person, and no more work goes into this.
- **Why it declines:** 7 sheets found 5 to 14 matching points (Ban-Tur (W), both Mahaxay (W), Ban-Poung, Kam-Keut (W), Bao-Lac (E), Paksane (E)); the copies in the two lists are often drawn differently (provisional sheets with generalized relief, blank areas), so grey SIFT points do not carry across. 4 found the right place but failed the spread or inlier line (Cheo-Reo (W) both lists, Tri Binh (W), Bong-Son (E); 92–190 m).
- **The planted accept is a collapsed fit:** the affine squeezed the whole scan into about 5 km. A scale check (1:100,000 within some per cent) would refuse it; the rule had none. Not changed after the score.
- **What holds:** when it accepted on real ground it was never wrong (19 of 19 within 150 m). A lead only, for a later study: SIFT on the sheets' line work, with a scale check, as a witness, not a placer.

## Second test, with a scale check (rule, 21 Dec, before it runs)
Tuệ: "add the scale check and test again on new sheets". The check should have been in the first rule: every sheet is 1:100,000, and that was known before the first test.
- **Scale check:** on all 517 placed sheets a scan pixel covers 8.18–8.51 m (median 8.47; one sheet per list at 14.3 m, a coarser scan). A fit is accepted only if, along both of its axes, a scan pixel covers 8.47 m ± 10% (7.62–9.32 m). The coarse scans would be declined, not placed wrong.
- Everything else as frozen after tuning; no new tuning.
- **New sheets:** from the same pool (placed in run b, a copy in the other list covering at least 80%, never asked on a page), leaving out the 40 already used; shuffled with seed 20261235; the first 30 whose whole scan is saved at half size (no downloads; added after the first draw stopped on a sheet with 60 tiles missing, before any match). Same planted ground (100 km east, west when east is under half covered).
- **Same marks:** at least 27 of 30 right; at most 1 accepted wrong; at most 1 planted accepted; kill under 24 right or 3 or more wrong in either line.
- **Expected before the run:** the check can only turn accepts into declines. It should remove collapsed fits; it cannot raise the right count, which is where the first test failed.

## Second test result (30 new sheets, scale check on, run once, 21 Dec): KILLED again
**18 of 30 right** (33–133 m off the run); **0 accepted wrong**; **0 of 30 planted accepted** (no planted fit reached even 20 points). The scale check refused nothing real: every fit with 30 or more points read 8.44–8.51 m per pixel, inside the band. As expected before the run, it can only stop wrong fits; the declines are matches that are not there (12 sheets: 4 to 38 points, or points in one part of the sheet). Both tests together: 37 of 60 right, 0 of 60 wrong, 1 of 60 planted (the collapsed fit, which the scale check now refuses).
**Stop.** The matching is not a way to place sheets of this series; it is a safe witness (never wrong when it says yes on real ground with the scale check) that says yes on about 60% of sheets. Not built into the pipeline.
