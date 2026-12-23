# Placing the remaining double sheets from their own print: rule (20 Dec 2026, written before any run)

Why: `double-not-built-look.md`. 213 double sheets; built on 170, scored once on the 43 set aside (`work/placement/inputs/double-set-aside.json`).

## Steps
1. **Corners.** Network finder, each sheet by the fold that never trained on it; km box as the check (S21, 12 px), as on the other double sheets. Nothing retrained.
2. **Numbers.** Read beside the corners found. Each number belongs to one edge. Which way round (level = east/west, or level = north/south) is read from the sheet.
3. **Position.** Sign from the order of two opposite values. Closed sheet: four edges. Open on a side: three edges; the width from the shape; east or west of the axis from a degree label, else from the catalogue.
4. **Accept** when the frame fits the sheet's shape within 1% and no two numbers of one edge differ. If the catalogue names another cell, accept only when every printed edge was read at both of its boxes; else a person.
5. The usual checks of `decide` follow.

Changes to these steps may be made while building on the 170, and are listed below. None after the 43 are opened.

## Pass, on the 43, scored once
- **Right:** no placed sheet over 100 m from the reference run. If one is, its printed numbers are looked at: the sheet counts as wrong unless all its boxes say the print is right and the reference is not.
- **Enough:** at least as many placed as the 428 run placed of the same 43: **33**.
- Both must hold. 0 wrong of about 33 bounds the share wrong at 9% (95%) only; the report says so.

**Before opening the 43:** the same two lines on the 170, where the 428 run placed 129. If the 170 do not meet them, the 43 stay closed.
**Kill:** fewer than 129 of the 170 after the steps above and one round of repairs: keep the old route for the sheets it places, and use the print only for closed sheets.
**Limits.** The reference frame of some sheets was typed by a person from the same numbers, so it is not a separate witness for the cell there. Nothing here sees a wrong origin.

## Changes while building
All made on the 170, before the 43 were opened.
- **Reading.** The text finder found about half the numbers. Each number is now read in the strip where it is printed, three ways, by vote (`box_numbers`). Of 694 printed numbers with a known value, 647 right, 37 wrong.
- **A third number order:** level = north or south, counted from the axes without a sign (Lang Son (W)).
- **Size.** Shape alone let two sheets through at two and five times their size; the height in pixels must also fit within 6%.
- **One number may be left out,** only when the numbers cannot all be right, and, with fewer than 7 numbers, only when it is one digit off and the catalogue agrees with the rest.
- **East or west on an open sheet** comes from the catalogue, not a degree label (those are not read yet): the same cell, or at most one sheet away with the other side of the axis more than 150 km off.
- **Step 4, conflict with the catalogue:** "all four (or eight) numbers read and fitting" stands for "every edge read at both of its boxes"; an open sheet has one box on its north and south edges.
- **S22, new stop:** on the open side the map's top and bottom lines end at the corner. Where they run on 13 px or more, the corner was put on a degree line. On 280 open corners: 11 px or less on all the right ones, 16 or more on the wrong ones (and on one sheet wrongly labelled open).
- **Km box check not used here:** the small arrows drawn at these corners fool it (5 of 138 right corners).
- **Scoring, "Right":** a sheet over 100 m is looked at, corners too, not only numbers: four reference corners on the 170 were themselves wrong.

## On the 170 (seen, not a test)
Placed **148** (428 run: 129; gained 26, lost 7). 141 have a reference: 137 within 100 m, median 9 m; on the other 4 the frame is the same and the picture shows the reference's corner off the frame corner
(Mu-Gia (E) NE, Pho Binh Gia (W) SE, Pak-Hin-Boun (W) SW, Borikhane (E) NE). Wrong catalogue cells planted on every sheet, 3,840 tries: none accepted. Both lines met, so the 43 may be opened.

## Result on the 43 (20 Dec, scored once, code `0319a50e`): first called PASS, **now FAIL on "Right"** (see the correction at the end)
- **Enough:** 34 placed, 33 needed (gained 4, lost 3).
- **Right:** 33 have a reference; 31 within 100 m, median 9 m. The other 2 have the same frame and differ at one corner, and the picture shows the reference's corner on a degree line, the new one on the frame corner
  (Hon-Gio NW, 24 px; Pak-Hin-Boun (E) NW, 18 px). So 0 wrong of 34, which bounds the share wrong at 8.4% (95%).
- One sheet is placed against the catalogue: Phu-Diên (E), filed one half off; its east edge prints 0K, as read by eye on 17 Dec.
- **Limits.** Claude looked at the two corners, knowing which was which; not blind. Counted strictly, without looking, "Right" would fail with 2 of 33. The coverage line was met by one sheet. The reference's frames share the print with this method.

## All 213
Placed **182** (148 + 34); the 428 run placed 162 of them. To a person 31: corners not square or declined, numbers that do not fit, frame line past the corner.
With the sheets built before (306 of 348): **488 of 566**, the 5 odd sheets counted as not placed. This is a sum of module runs on partly seen sheets, not a clean run.
Six corners of the reference run are off the frame corner by 18 to 50 px (110 to 310 m on the ground): Mu-Gia (E), Pho Binh Gia (W), Pak-Hin-Boun (W) and (E), Borikhane (E), Hon-Gio.

## Fault found after the test (20 Dec): the origin shift was left out
The saved control points of `own_print` stood on the survey's own origin, 514 m west and 27 m north of the ground, while `place` (the first 348 sheets) already puts that right. Found when the blind ground points were scored on the new positions. `shift_m` is now a setting of the module and all 213 were rerun.
The test above compared frames and corners in km, before any shift, so its numbers do not change (rescored: 148 and 34 placed, 137 and 31 within 100 m).

## Correction after blind clicks (20 Dec, evening): the test on the 43 does not pass
Tuệ clicked the doubtful corners blind (`blind-clicks-reference.md`). Hon-Gio NW: the click is on the new corner (1 px), so the reference was wrong. **Pak-Hin-Boun (E) NW: the click is on the reference's corner (1 px) and 17 px from the new one.** The new corner is wrong there, and the sheet lies 114 m off against 100 allowed.
- **Right: FAIL**, 1 of 33 sheets over 100 m (3.0%, at most 13.6% at 95%). **Enough:** still met, 34 of 33 needed.
- The reading "0 wrong of 34" came from Claude's look at the picture, knowing which corner was which. It was wrong.
- On the 170, the other 4 far sheets are put right by the clicks: 141 of 141 within 100 m.
- The method stays as it is for the clean run. It is not repaired on this sheet: the 43 are seen now, and a repair would need fresh sheets to be tested on.
