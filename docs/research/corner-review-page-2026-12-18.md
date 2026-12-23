# Corner review page (18 Dec 2026)

Tuệ asked for a small reviewer and input module so the sheets that go to a person get fixed right, and the error is visible.
Option 1 of 3 chosen: the corner-click page first, one test, other page types wait.

## Idea gate
- **Bet:** placement paper, human cost of placement by reason (today 87 sheets, 7.8 h, 0.82 min per sheet, one mixed number).
- **Smallest test:** the 15 sheets (2nd edition, `corners-refined-all-561.json`) with exactly one declined corner. One click each. 12 have a reference in `corpus-o` to score against; 3 do not (shown, not scored).
- **Kill:** more than 3 of the 12 scored clicks leave the placement over 100 m from the reference, or the mean time per sheet is over 1 minute.
- **Baseline to beat:** the finder's own guess for the declined corner, scored the same way: 5 of 12 within 100 m (Luan Chau 2,244 m and Ron 1,633 m are far off).

## How it scores
The four corners (three the finder accepted, plus the click) are fitted to the frame's km grid (`frame_km`, one global offset of the km grid to the projection, never per sheet), then compared with the `corpus-o` placement at the reference's own pixels (largest ground displacement, as `clean_b_fix_tests.py` test A). Comparing the click with a "reference corner" pixel was too noisy (30 px median even for accepted corners), so that is not used. The reference is a check, not the truth.

## Use
`scripts/placement/corner_review.py` (`prepare` in the OCR venv, tile host only, 15 windows; `page` and `score` in the train venv). Page at http://localhost:8797, one window at a time, window moved off the guess by up to 140 px so its centre does not give the answer; click the thin inner frame line corner; Enter saves; `u` = can't find it; arrows move. After Enter it shows seconds, the distance from the reference and the finder's own guess. Answers: `vma-fresh-run/main/work/indochine-100k/corner-review/answers.json`; `score` prints the table and writes `person-corners.json` (the fixed corners, full-resolution pixels; nothing feeds back into a run).

## Result (18 Dec, Tuệ clicked all 15, one operator, one sitting)
- 15 of 15 clicked, none "can't find". **Mean 3.0 s, median 3.0 s per sheet** (kill line: 60 s). Today's mixed human cost is 0.82 min (49 s) per sheet.
- 12 sheets with a reference: **10 right, D = 4 to 12 m (median 8 m); 2 over 100 m** (Luan Chau 1,233 m, Ron (W) 1,563 m). Kill line (more than 3 of 12 wrong): **not reached**. Finder's own guess on the same 12: 5 right.
- The 3 without a reference (Tourakom (W), Phsar Oudong (W), Paksane (W)) are clicked, not scored.
- **The two misses are probably the score, not the clicks.** Their frames are irregular in the km list: Luan Chau `frame_km` is 73.9 km wide (the series is 37.5 x 50), Ron (W) 51.6 km tall. With the click, the four corners fit the km frame to 26 m and 19 m, so the click agrees with the other three corners. The km-grid score needs a regular frame; for these two it cannot be trusted. Not proven: needs a look at the two sheets (the reference called both "automatic").
- Limits: one operator; the reference is a check, not the truth; feedback was shown after each click (could teach, cannot change that click); 15 sheets only.
- Reading: a person fixes a declined corner in about 3 s and lands within about 12 m on 10 of 10 regular sheets, against 5 of 12 for the finder's guess. This lowers the human cost of these sheets; it does **not** raise the count placed without a person (the 455 bar), because a clicked corner is a person's work.
- Clicks saved in `person-corners.json` (full-resolution pixels). Nothing feeds a run.

## The two misses, looked at (18 Dec; corrects the guess above)
Compared all four corners of each sheet with where the `corpus-o` placement puts them (frame corners through the reference's own fit, global offset removed).
- **Luan Chau** (double-width sheet, 73.9 km, 117.7 px/km both ways, so the km frame is regular here): all four corners, the three the finder accepted 9/9 **and** the click, sit the same 136 to 145 px (about 1.2 km) west of the reference. The click agrees with the other three; it is not the cause. The printed ticks decide: 20 ticks located; the **reference passes** (longitude median error 445 m, inside the frozen band 521 m +/- 150), the placement from this run's corners **fails** (1,937 m). So the reference is right and this run's frame is shifted. In `clean-c` the sheet went to a person (S3, S10, S20): the checks caught it. A finder that accepts three corners unanimously and is still 1.2 km off is a silent wrong accept to count in the paper.
- **Ron (W)**: the click and the NE corner agree with the reference to 2 px. The finder's two bottom corners (SE, SW, 9/9 votes) are 186 to 192 px (about 1.6 km) above the reference's. No printed ticks were located on this sheet ("too few ticks"), so nothing arbitrates; its km frame is 51.56 km tall (series 50), also odd. **Open: needs a look at the bottom of the sheet.**
- So the page did what was asked: it showed errors, and one of them is in the finder's unanimous corners, not in the click. The score for these two says "wrong" for a reason the page cannot assign by itself; the printed ticks can, where they exist.
