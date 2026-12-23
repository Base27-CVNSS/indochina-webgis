# One chain from the final run: positions, measure, shift (rule, 23 Dec 2026)

Written before the reading below. Tuệ: take the shift from all the measured sheets, not from the subset used in development, and bring everything to the last run.

**What was mixed.** The decisions come from run `modules-2026-12-23-a`. The shift (514 m east, 27 m south) came from 119 sheets matched by relief on early placements; the measure was read on positions that already had it; nine of the records added last lacked the last step (4 to 77 m).

**Chain.**
1. *Positions on the printed origin*, all 580, no shift. The 533 automatic sheets: corners and frame of the run (second look first), through `final.position`. The 47 others: the recorded answers of the operator and the printed lines, as published, with the shift taken out. Every corner tied to the grid.
2. *Reading.* The measure as fixed in `auto-measure.md`, read once on these positions, all 580 together.
3. *Shift* = minus the median, east and north apart, over the measured sheets, of each sheet's mean supported reading; to the nearest meter. The mean within a sheet, because readings come in cells of 30 m and a median of them cannot resolve the shift; the median over sheets, because a few sheets are far off.
4. *Error* of a sheet = median length of its supported readings after the shift. No second reading.
5. *Tests*, marks as before: 120 planted shifts on 40 sheets, at least 80% recovered within 150 m; rivers against relief, median at most 200 m; the shift against the relief matching of Supplement S5 (125 sheets, another matcher), within 60 m. New, reported: the shift from a random half of the sheets applied to the other half (1,000 splits).

**Known before the reading.** On the readings already made (shifted positions) step 3 gives 507 m east and 15 m south (95% 497–516, 5–22). Step 3 was chosen after seeing that. The new reading is expected within about 15 m of it.

**Not changed.** The run itself works with 514/−27 inside (`series.json`, `shift_m`), where it cancels: the tick check compares with an offset measured under it. No decision depends on the new value.
**Site.** Loaded later the same day (end of this note).

## Result (23 Dec 2026, read once)
Shift **505 m east, 13 m south** (95% 497–516, 3–24), from 472 sheets; 17 m from the old 514/27, 2 m from what was expected.

| | Before (shifted positions, old shift) | Now |
|---|---|---|
| Measured automatically | 473 | 472 (10 in, 11 out; 447 also placed automatically) |
| Typical error; over 600 m | 108 m; 32 | 112 m (107–120); 31 |
| On the printed origin | 517 m | 514 m |
| Measured in all; typical; over 600 m | 517; 120 m; 34 | 519; 116 m; 33 |
| Not settled; no points | 39; 24 | 37; 24 |

Tests: planted 115 of 120 (largest miss 420 m, one more over the limit than before); rivers against relief 91 m on 411 sheets; relief alone 17 m from the shift; a random half applied to the other half 113 m. All marks met. No sheet measured both times crossed 600 m.
Shift by single and double edge: 519 and 499 m east.
All numbers and figures: `scripts/placement/paper_numbers.sh` (under a minute); `checks.py` builds every phrase from the data. (Site: see the end.)

## Later the same day
- **579 records.** Ke-Bang (W) is a second paper copy of Ke-Bang (E) (`inputs/duplicates.json`); left out. Every two records of one edition on one frame were compared: no other. The four whole sheets that share ground with their halves (Poste du Lac, Phnom Leach, Luân Châu, Vientiane Ban Keun) are other printings. Scored without it, no number of the measure changes.
- **Rivers and relief apart** (`apart.py`): 512/−15 on 459 sheets, 506/−15 on 424. The article uses these as the check in place of the early relief study of 119 and 125 sheets, which stays in the supplement.
- **Site loaded** with Tuệ's yes: 579 files (`publish_final.py`, `load_final.sh`), none refused; read back, 579 of 579 equal, no status changed. Undo: `load_final.sh undo apply`, or `vma-snapshots/261223-100k-live-before-final-shift.json`. Ke-Bang (W) stays archived.
