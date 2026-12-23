# The double-edge method on the other 120 double sheets: rule (20 Dec 2026, written before any number is read)

**Why.** 213 double sheets take their frame from their own printed km numbers. The other 120 take it from the catalogue and are checked by the ticks. One method for all double sheets would be simpler and may place more: 93 of the 120 are placed now, and 17 of the 27 stopped have no corner problem.

**Method.** `box_numbers` and `own_print` exactly as committed for the clean run (`8612e4b6`). Corners, edge and open side as in that run. No setting changed. The only new input is the catalogue's cell of each sheet, from `grid-cells-561.json` (`inputs/catalogue-cells-2nd.json`).

**These sheets.** `own_print` was not built on them, and no number was read on them with `box_numbers`. They are not unseen: corners, km box and another corner reader were tried on them.

## Marks, scored once
- **Right:** every placed sheet with a reference is within 100 m of the reference run. One over is a fail. Claude's look does not excuse a sheet; only blind clicks may, later, and the first score stays in the report.
- **Safe:** each sheet is tried again with the catalogue's cell moved to each of its 8 neighbours. No frame over 1 km from the sheet's reference may be accepted.
- **Enough:** at least **93** of 120 placed, as many as now.

## What follows, fixed now
- **All three met:** the method replaces the catalogue route on these 120. The paper has one method for double sheets.
- **Right and Safe met, Enough not:** it may only serve as a second route. A sheet placed now stays as it is, unless the print places it on another frame (over 1 km): then a person. A sheet stopped now is placed by the print if `own_print` has no stop and the present stop is only S12 or S20 (ticks). It must add at least **5** sheets, or it is dropped.
- **Right or Safe not met:** dropped; 488 stands. No repair on these sheets.

Either use needs a new clean run before the number goes in the paper.

**Limits.** The reference read the same print, and a person typed some of its frames. Nothing here sees a wrong origin.

Scorer: `work/placement/score/own_print_2nd.py`.

## Score 1 (20 Dec): FAIL, on a wrong input
Right: 48 of 76 within 100 m. Safe: 184 wrong of 720. Enough: 94 placed. Full text: `double-print-120-score-1.txt`.
27 of the 28 sheets over 100 m are about 1,211 km off. Cause: Claude wrote the catalogue's cells counted from the false origin (700 km, 1000 km) and called them km from the survey's axes, which the method expects. Checked on 322 standard sheets: as given 1,231 km off, less 700 and 1000 km a median of 13 m.
**Repair:** the cells less 700 and 1000 km. Nothing else: no setting, no rule, no mark. The sheets are scored a second time, after the first score was seen, and the report says so. The other sheet over, Bac-Ninh (W) at 101 m, has nothing to do with this fault.

## Score 2 (20 Dec, cells counted from the right origin): FAIL on "Right", by one sheet at 101 m
| Mark | Needed | Score 2 |
|---|---|---|
| Right | all within 100 m | **82 of 83: not met** (Bac-Ninh (W), 101 m; median 11 m) |
| Safe | no wrong cell of the planted ones | 0 of 720: met |
| Enough | 93 of 120 | 103: met (17 gained, 7 lost) |

By the rule the method is not adopted; 488 stands. Full text: `double-print-120-score-2.txt`.
- **Bac-Ninh (W)** is stopped today by the km box check (S21: a corner differs from the corner the km box gives). `own_print` does not have that check.
- **As the second route written above** (only sheets stopped by S12 or S20 alone), 15 sheets would be added and Bac-Ninh (W) would not be among them: 6 have a reference, all within 18 m; 9 have none. The rule allowed that route only with "Right" met, so using it is a change made after the score, and the paper would have to say so.

## Settled by blind clicks (20 Dec): the fail stands
The new SE corner of Bac-Ninh (W) is wrong by 15.5 px (`blind-clicks-bac-ninh.md`). "Right" is not met, the method is not adopted on the 120, and the clean run's 488 stays the paper's number. The error is in the corner, not in the print reading: the frame in km is right.
**Lead, not a result:** with the km box check added, or as a route only for sheets stopped by S12 or S20, 15 more sheets would be placed (503). Both were seen after the score, so they need other sheets to be tested on.
