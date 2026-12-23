# Tick finder from the grade label: rule, fixed before the test

Written 17 Dec (morning), after the look at the five suspect sheets (`tick-frame-fit.md`): the old finder takes the strongest ink stroke near where it expects a tick, and on sheets that print a km grid it often takes a grid line or the frame line.

**Finder (new).** For each tick whose label the tick reader (v3) accepted:
1. Cut the frame strip around where the run's corners expect the tick (same place as now): 600 px along, from the neatline out to 200 px beyond it.
2. Read it with the local OCR (PP-OCRv5 mobile, `ocr_worker.py`, boxes on). Keep the text boxes whose digits match the printed value: longitude `115ᴳ40'` style = the integer part and the two decimals both found in one box, or in two boxes side by side; latitude = the integer box and the decimal box one above the other.
3. The label's position along the side = the centre of the matched box (longitude), or the midpoint between the two boxes (latitude).
4. Snap to the strongest short stroke in the tick band (the same band the old finder scores) within 30 px of that position. If there is no stroke, use the label position.
5. No matching label → no tick (the sheet may then have too few ticks).

**Test sheets.** The 30 band sheets (`band-ids.txt`) and the 6 looked at (Són La (W) and the five suspect sheets). Band frozen (+521 / -33 m, 150 m; `tick-frame-check.md`).
**Pass (fixed now).** On the 30 band sheets: at least as many pass as the old finder (25) and no more outside (1). On the 6 looked-at sheets, where the reference is known right by eye: at least 5 of 6 pass (the old finder: 0 of 6).
The 11 moved sheets with the fresh-run frames are reported as information (a finder that passes them would be wrong).
If it passes, the next named run uses it inside the `tick-frame` stage (needs Tuệ's yes).

**Amendment (17 Dec, before any OCR was run; seen on the first crops only):** some longitude labels carry more text in the same box ("114ᴳ70' E. Paris"), so the box centre is far from the tick. Step 3 for one-box longitude labels becomes: the position of the decimal separator inside the box, estimated from character position (box left + width x characters before the decimal part / all characters). Nothing else changes.

## Result v1 (17 Dec, scored once): FAIL
`work/placement/looks/labelfind/` (588 crops, OCR 272 s on the Mac), `ticks-label.json`.
| Sheets | v1 label finder | old finder | mark |
|---|---|---|---|
| 30 band sheets | 20 pass / 10 too few / **0 outside** | 25 / 4 / 1 | ≥25 pass, ≤1 outside: **not met** |
| 6 looked-at (reference right by eye) | 1 pass / 5 too few / **0 outside** | 0 pass | ≥5: **not met** |
| 11 moved, fresh frames (information) | **10 outside** / 1 too few | – | – |
Never outside on a right sheet; catches every wrong frame; fails on coverage. Cause (information): 61 of 322 latitude labels read but not matched: the decimal box ("80") overlaps the integer box ("239", G read as 9) by a few pixels and v1 required a gap of 0 or more; 5 of 266 longitude labels missed.

## Rule v2 (written before any v2 result; tested on new sheets)
Same finder, one change: latitude decimal box may start up to 15 px (before upscale) above the integer box's bottom (overlap allowed). Test sheets: 30 new sheets drawn at random (seed 20261219) from the 2nd-edition sheets placed by both `corpus-o` and `fresh-c` with the same control points, excluding every sheet used before (band 30, 5 first controls, 6 looked-at, 11 moved). Pass: on the 30 new sheets, at least as many pass as the old finder on the same sheets and no more outside than the old finder. Both finders are run on the new sheets.

## Result v2 (17 Dec, 30 new sheets, scored once): FAIL
| 30 new sheets (seed 20261219) | pass | too few | outside |
|---|---|---|---|
| v2 label finder | 26 | 3 (one sheet with no accepted labels at all) | **1** (Vang Vieng (E)) |
| old finder | 27 | 3 | 0 |
Mark: at least as many pass and no more outside than the old finder: **not met on both counts.** The old finder stays in S20. Stopped here: two rounds on fresh sheets is the limit before more tuning becomes fitting to the test sheets.
What holds (information): on the 6 looked-at sheets and the 11 moved sheets, reading the label removes the frame-line and km-grid decoys (0 of 6 false alarms, 10 of 10 wrong frames caught). On ordinary sheets the old finder is as good or better. A combined rule (accept a sheet when either finder passes it) is a new rule and was not tested.
