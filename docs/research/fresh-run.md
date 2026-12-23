# Fresh run from bare scans: plan and rule

Written 2026-12-16, before any fresh corner is used in a run. Follows `corner-finder.md`, `corner-finder-fine-step.md`, `corner-finder-folds.md`.
Tuệ chose (16 Dec): run fresh with the fix lists excluded, and report both numbers side by side.

## Question
If every operator input is left out of the starting point (saved corners, hand lists, typed values), how many sheets does the pipeline still place without a person, and where does it put them?

## What is replaced or emptied in the fresh copy (nothing else changes; code is the committed code)
1. **Rough corners**: the five-fold finder guesses (`corner-finder/folds/rough-corners.json`, each from a model that never trained on that sheet) replace the saved corners: the 2nd-edition sheet JSON corners and the 1st-edition `live` corners of `corner-audit-325/audit.json`. The windows for the fine steps are cut around the guesses.
2. **Fine steps** (17 Dec, Tuệ's choice before the run: version 2 of step A, the nine-start vote for the 2nd edition and recentred cuts for the 1st; see the step A result below; the side finder of `side-finder.md` is not used). Originally unchanged: the 2nd-edition line finder (`refine_corner_561`) and the 1st-edition U-Net (`corner_model_325`, trained on 120 labelled sheets of this edition; first-edition sheets it trained on are named in the report).
3. **Hand lists emptied** (2nd edition, `grid_trial_561.py`): `MOVED`, `CORNER_ERROR`, `PRINTED_X`, `SCAN_SIZE`.
4. **Typed values emptied** (1st edition): `km-type-325/score.json`, `km-type-odd-325/score.json`. Sheets that relied on them go to a person.
5. The live-site positions (`first-325/live-after-write-2026-12-07.json`) stay as the *reference to compare with*, never as a placing input.

## Reference
Run `2026-12-16-corpus-o` (route 0.7.1): 479 of 566 placed without a person (2nd 310, 1st 169 + 10 typed/odd ones counted as placed as in the paper's Table 2).

## Rule (fixed now)
- **Count:** sheets placed without a person in the fresh run, per edition and in total.
- **PASS** needs both:
  1. at least **455** of 566 placed without a person (95% of 479; raised from 432 by Tuệ on 17 Dec, before any fresh-run result);
  2. of the sheets placed in both runs, at least **99%** have `deviation_m` (the pipeline's distance from the live reference) no more than **100 m** above the reference run's value for that sheet.
- **KILL**: fewer than **383** (80% of 479) placed. Then the finder is not enough and the paper keeps "corners saved from earlier runs".
- Between: failed, not killed; the list of sheets that fell out is the next to-do.
- Reported, not scored: sheets placed in the fresh run but not in the reference (each goes to Tuệ look, never auto-accepted); sheets that moved from placed to a person and why (first failed check); the first-edition sheets the U-Net had trained on, counted separately.
- One run. A changed bar after the result is not allowed; a code fix goes in as a new, named run.

## Steps
A. Fresh corners for all 566 sheets: finder guess → windows cut around it (tile host, at most 2,000 requests) → fine step. Report against the current corners (information).
B. Build the fresh copy (the deposit layout `rerun/repo`, `rerun/main`, run with `VMA_REPO`, `VMA_MAIN`), replace the inputs above, `vma-place check`, `vma-place run --corpus indochine-100k`.
C. `vma-place report <fresh> --against corpus-o`; score the rule; look at the new and the lost sheets.

## Step A result (2026-12-16; information, no pass mark)
Fresh corners for all 566 sheets: finder guess (five folds) → window cut around it → existing fine step (`scripts/indochine100k/corners_fresh.py`; 2,264 windows, 200 tile requests).

| Edition | sheets | same as the current corners (≤12 px) | differ | declined | median / p90 difference |
|---|---|---|---|---|---|
| 2nd | 348 | 310 | 32 | 6 | 0.02 / 0.12 px |
| 1st | 218 | 188 (+3 without a current corner) | 1 | 26 | 0.25 / 0.56 px |

Against the reference run's placed sheets: 2nd, 290 of 310 same, 15 differ, 5 declined; 1st, 169 of 189 same, 19 declined (mostly the typed-frame sheets), 0 differ. The differing sheets are the ones the hand lists exist for (scan-size, off-frame sheets). A fresh run with the lists emptied should therefore lose about 40 of the 479, close to the pass line of 432.

## Step A fixes, version 2 (development; written after seeing the step A failures, scored on the same 566 sheets)
Script `scripts/indochine100k/corners_fresh2.py`: 2nd edition, nine starts around the guess (offsets -20/0/+20 px), answer only if at least 6 land within 4 px of their median, else decline; 1st edition, if the four cuts disagree by more than 3 px, recentre them on the first answer and ask again (same 3 px rule).

| Edition | same as current (≤12 px) | differ | declined | placed in the reference but now differing / declined |
|---|---|---|---|---|
| 2nd | 298 (was 310) | 9 (was 32) | 41 (was 6) | 2 / 29 |
| 1st | 197 (was 188) | 3 (was 1) | 12 (was 26) | 2 / 6 |

Trade: fewer silent differences, more declines. These counts are development: the sheets are all seen, and the version was chosen after the failures. The fresh-run bar was then 432 pass, 383 kill; the pass line was raised to 455 on 17 Dec, before the run.

A frame-size check against a cross-fitted median (flag a side more than 25 px off) flags 5 of the 9 sheets that differ and 33 of the 298 that agree (25 sheets of the series have a non-standard scan size, so the size cannot be assumed for every sheet). It does not catch the 16-28 px double-border cases (below the tolerance the series' own spread allows). Not added.

## Long-line rule (development, 16 Dec; Tuệ's idea from the look at the failures)
Look (14 corners): the "double border" failures are decoys, not a second frame line: the km label text row and short margin lines,
chosen when the colour test could not decide and the old fallback took the line nearest the start. The true frame lines are long
and unbroken; the km label sits just outside them. Script `scripts/indochine100k/refine_long_561.py` changes only that fallback
(frozen `refine_corner_561.py` untouched). Guard set before: no corner that agrees now (<=12 px) may get worse.

Three variants were tried on the same 348 second-edition sheets (single start from the five-fold guess; all reported):

| Variant | sheets same as current | differ | declined | corners fixed | corners made worse |
|---|---|---|---|---|---|
| old fallback (nearest line) | 310 | 32 | 6 | - | - |
| innermost long line | 318 | 24 | 6 | 21 | 7 (lines inside the map, about 60 px in) |
| nearest long line | 309 | 33 | 6 | 0 | 1 |
| innermost long line within 35 px of the nearest (band) | 324 | 18 | 6 | 21 | 1 (61272041 NE, 30 px) |

None meets the zero-regression guard. The band width (35 px) was set from the look (label row about 25-30 px outside the frame),
so the band variant is tuned on these sheets. Not adopted without Tuệ's decision.

## Result: run `2026-12-17-fresh-c` (scored once, 17 Dec)

**Count: 452 of 566 placed without a person** (2nd edition 286; 1st edition 166). Pass line 455: **not met, by 3 sheets.** Kill line 383: not reached. Verdict by the rule above: **failed, not killed.**

**Deviation check (second pass condition):** of the sheets placed in both runs, 432 of 444 are within 100 m of the reference run (2nd edition 268 of 279; 1st edition 164 of 165) = 97.3%, under the 99% line. Not met either.
Method note: the 2nd-edition figure compares fresh and reference placement at the same control points (not each against the live site); the 1st-edition figure uses `deviation_m` from the route table. The 12 sheets that moved far:
- 2nd edition: Tang Phloch (E) and (W), about 25 km; Plei Ku (W), Ron (E), Mu Gia (E and W), Pak Hin Boun (E and W), Mahaxay (E and W), Ban-Poung (E): 1.7-2.2 km.
- 1st edition: Kompong Thom (W), 71 m to 2,850 m.
Each is a wrong place in one of the two runs; the look decides which.

**Moves from placed to a person:** 2nd edition mostly "S3 corner declined" (the fine step's vote now declines a corner). 1st edition mostly sheets whose frame was typed by a person and whose cell is now unread (S15, S17), which the rule counts as expected loss.
**New placed sheets** not in the reference (each goes to Tuệ's look, none auto-accepted): 2nd edition Cam Pha ouest (W), Keng Kabao, Kompong Som (W), Phu Diên Châu (E), Sam-Neua (E), Savannakhet, Söng Cau (E); 1st edition Ron (W).
Full list: `work/placement/runs/indochine-100k/2026-12-17-fresh-c/report.md` (in the fresh-run copy). Not yet reported: the 1st-edition sheets the U-Net trained on, counted separately.
Limits: cached witnesses (tick strips, margin reads) were built from saved corners.

**Cause of the 11 far-moved 2nd-edition sheets (17 Dec):** the frame-size rule, not the corners. The pixel positions of the control points are the same in both runs. In the reference, hand lists set the frame ("scan size: whole cell" for 10 sheets, "printed kilometres" for Ron (E)); with the lists empty, `rectangle()` in `grid_trial_561.py` stretched the side of any scan more than 2.5% off 37.5 x 50 km ("long frame", marked provisional): 38.6 km wide instead of 37.5, a shift of about 1.1 km. 28 of the 286 placed 2nd-edition sheets rest on this unchecked rule and 11 of them moved over 1 km. Without them the count is 424 of 566. Both numbers are reported; the bar is unchanged. Next (not started): an independent witness for the frame width (the printed coordinate ticks, which the tick reader already reads; these sheets print degrees in grades from Paris, not kilometres), as a new rule and a new named run, set before any score. Details: `work/placement/looks/fresh-c-look-list.md`.

**Tang Phloch (E), looked at by Tuệ (17 Dec):** a whole sheet with its full frame, title and margins, scanned at fewer pixels than most. So the reference (37.4 x 50 km) is right and the fresh placement (22 x 30 km) is a wrong accept: the automatic rule takes the scale from the median scan size in pixels and reads a small scan as a small sheet. Tang Phloch (W) has the same scan size and the same fault (not looked at). This is the strongest case for option 3 (an independent witness for the frame size).

**Correction (Tuệ, 17 Dec):** Tang Phloch (E) prints coordinates only, no kilometre grid (marks such as 113°10' and 13°40', in grades from Paris). So the frame-width witness is the coordinate ticks. The tick reader's accepts already hold Tang Phloch (E): longitude 113.1 and latitudes 13.1, 13.3, 13.4; Mu Gia (E) has five longitude and six latitude reads. Not yet used by the frame rule.

**Tick-position check (17 Dec, information, no pass mark):** `scripts/indochine100k/tick_position_check.py` finds each printed coordinate tick whose label the tick reader accepted, keeps its pixel position, and measures where each run's placement puts it (median per axis, metres; 1,209 tile requests from R2, 2 catalogue reads). Output `work/placement/looks/tick-pos*.json`.
- 5 random unchanged sheets (controls): longitude +464 to +528 m, latitude -2 to -62 m. The +500 m in longitude is the series' known datum shift (`shift_m` 514 m east in the profile), so a right placement reads about (+514, -20).
- 11 moved sheets, reference: the same signature on 10 (lon +477 to +549, lat -11 to -48); Tang Phloch (E) longitude -1,987 m rests on a single longitude tick.
- 11 moved sheets, fresh: latitude -340 to -971 m on the nine 1 km sheets, and 7-14 km on Tang Phloch (E and W). All 11 are wrong in the fresh run, and the reference is right.
So the printed ticks separate right from wrong frames on these sheets. A cut-off must not be set on these 11 sheets: a rule for a new run takes its limits from the control spread only, written before that run.

## Result: run `2026-12-17-fresh-d` (17 Dec, scored once; Tuệ away, heavy runs allowed)
Same inputs as `fresh-c` plus the tick-frame stage and route signal S20 in check mode (`tick-frame-check.md`, frozen band; commit 539208b2; FRESH-CHANGES item 9). The frame-from-ticks variant failed its own test (`tick-frame-fit.md`) and was not used.
- **Count: 412 of 566** (2nd edition 246, 1st edition 166). Pass line 455 not met; kill line 383 not reached: **failed, not killed.**
- **Deviation check: 407 of 408 = 99.8%** within 100 m of the reference: **met.** 2nd edition 243 of 243; the one miss is Kompong Thom (W), 1st edition (71 m -> 2,850 m), untouched by S20.
- S20 flagged 85 2nd-edition sheets (51 too few ticks, 34 outside the band); 41 went to a person on S20 alone. Of the 28 provisional "long frame" sheets placed in `fresh-c`, 15 stay placed: their ticks agree with the longer frame.
- Newly placed against the reference (to Tuệ's look): Keng Kabao, Kompong Som (W), Söng Cau (E).
- Preflight `vma-place check` reported only "free disk 6 GB, under 8 GB"; run anyway (a run writes about 27 MB). Nothing deleted.
**Reading:** S20 removes every wrong 2nd-edition frame seen so far at the cost of about 40 sheets. The cost is mostly the tick finder (too few ticks, mislocated ticks near the frame), not the band. Next lever: a better tick finder, under its own rule, then a new named run.

## fresh-e (17 Dec, 11:59-12:35; Tuệ's yes): combined tick check + print-only cell (candidate)
Changes: FRESH-CHANGES 11-13 (combined S20 with the label finder on every harvested tick; route-325 0.8 `print_only_cell`; `.venv-train` rebuilt after a cleanup session deleted it: torch 2.15.0, all four stages that use it were cache hits, so no number depends on it). Only the tick-frame stage ran (35 min, 5,924 tile requests for label crops).
- **Placed: 427 of 566** (2nd 253, 1st 174). Without the 8 candidate sheets: **419**. Pass line 455: **not met**; kill line 383: clear. Not killed.
- **Deviation check: 421 of 422 = 99.8% within 100 m of the reference: met.** 2nd edition 249 of 249; the one miss is still Kompong Thom (W), 1st edition (71 m -> 2,850 m).
- The 8 candidate 1st-edition sheets (no catalogue cell, frame from the print): all within 32 m of live (Hon-Gio 32, Cap Pak-Loung 22, Hon-Vat 15, Tuy-Hoa 13, Ma-Li-Po 10, Poulo-Gambir 9, Savannakhet 8, Ha-Lang 6 m).
- 2nd edition placed here but not in the reference: Söng Cau (E), Sam-Neua (E), Keng Kabao, Kompong Som (W) (no reference to compare; for Tuệ's eyes).
- To a person: 2nd 95 (S3 41, S20 34, S12 9, S10 6, S7 5); 1st 44 (S15 22, S10 8, S19 7, S11b 5).
| run | placed | wrong seen (>100 m vs reference) |
|---|---|---|
| reference corpus-o (hand lists) | 479 | – |
| fresh-c | 452 | 12 |
| fresh-d (S20) | 412 | 1 |
| **fresh-e** | **427** (419 without candidates) | **1** |
Not yet the paper's run: one clean run from scratch is still needed (ledger).
