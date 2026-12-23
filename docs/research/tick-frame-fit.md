# Frame from the printed ticks (2nd edition): rule, fixed before the run

Written 17 Dec, Tuệ away with heavy runs allowed ("fix the tick and frame and grid reader. make sure it works").

**Question.** Can the printed coordinate ticks set each 2nd-edition sheet's frame on their own, without the frame-size rule and without the hand lists, and agree with the reference placement?

**Method.**
1. Ticks: every interior tick whose label the tick reader (v3) accepted, located by the existing finder (`locate_tick`), searching near where the *fresh-run* inputs expect it (cwd = the fresh-run copy, whose sheet files carry the fresh corners; the neatline lines there are still the saved ones: a known limit).
2. Fit per axis: longitude grade = a x + b y + c from the longitude ticks; latitude grade likewise from the latitude ticks. RANSAC over pairs and triples, inlier if within 150 m; the fit needs at least 3 inliers per axis, from both opposite sides (T and B; L and R). Otherwise the sheet has **no tick frame**.
3. Place: the fitted grades, plus the series' datum shift from the profile (`shift_m` 514 m east, -27 m north), give lon/lat for any pixel.

**Yardstick.** The reference run `corpus-o` placement, at the four frame corners of the sheet. A sheet **agrees** when all four corners are within 150 m.

**Pass marks (fixed now).**
- Coverage: at least 80% of the 348 2nd-edition sheets get a tick frame.
- Agreement: of the sheets placed in the reference that get a tick frame, leaving out the 11 moved sheets, at least 95% agree.
- The 11 moved sheets are reported (does the tick frame side with the reference or the fresh run), not scored.
If both marks pass, the tick frame becomes the frame for the 2nd edition in the next named fresh run, and sheets with no tick frame go to a person. If not, the frame-size rule and the S20 check stay as written in `tick-frame-check.md`.

**Limits.** The reference is a claim, not the truth: agreement measures the two witnesses agreeing. Tick labels were read at crops placed from the saved corners.

## The km grid reader (S6), looked at 17 Dec
`grid_ruler_561.py` measures the period of the 1 km grid lines (magenta ink) in the four 600 px corner windows. It measures a frame on **5 of 347** sheets in both the reference and the fresh run (width 3, height 4), and none of the moved sheets. Top frame strips (`work/placement/looks/strip-T-*.png`): Mu Gia (E) and Tang Phloch (E) print a plain double frame with grade labels and short ticks, with no kilometre bar or grid; Són La (W) prints a striped bar and kilometre labels (480, 490). So the km grid is not a series-wide witness for the 2nd edition; the printed grade ticks are. A bar reader for the sheets that have one stays a later option.

## Result (17 Dec, scored once): FAIL on both marks
Ticks located on all 348 sheets from the fresh-run copy (22,070 tile requests from R2, 0 errors; `work/placement/looks/ticks-fresh-all.json`; fit `tick-frame-fit-result.json`).
- **Coverage: 239 of 348 (68.7%)**, mark 80%. Missing a tick frame: 65 sheets lack 3 longitude inliers from both sides, 13 lack latitude, 31 lack both.
- **Agreement: 209 of 224 (93.3%)**, mark 95%.
- Moved sheets (reported, not scored): 9 of 11 have a tick frame and all 9 side with the reference (23-115 m from it) against the fresh run (1.8-25 km). Tang Phloch (E) and Mahaxay (W): no tick frame.
- The 15 that disagree: 4 just over the line (Blao (W) 155 m, Tam Ky (W) 156, Kompong Thom (W) 180, Phu Gia 185), 1 at 369 m (Chamnop (E)), and 10 at 0.45-3.1 km: Lao-Kay (W), Battambang (W), Tchépone (E), Dong-Van (E), Khê Kiên (W), Phong Thô (E), Pho Bình Gia (E) and (W), Poste du Lac, Bac-Ninh (W). Either the reference is wrong on these or a tick was misread; they go on the look list (the reference is a claim).
So by the rule the tick frame does not replace the frame-size rule. The next named run uses the S20 band check (`tick-frame-check.md`) as written.

## The 5 "suspect" reference sheets, looked at (17 Dec morning): the reference is right
Pictures: `work/placement/looks/suspect/*.png`, one panel per accepted tick: green = where the finder put the tick, red = where the reference placement puts that printed value (after the frozen datum shift).
On all five (Tchépone (E), Dong-Van (E), Poste du Lac, Bac-Ninh (W), Pho Bình Gia (W)) the red line falls on the printed mark under its grade label every time; the large offsets (0.3-1.7 km) are all green lines sitting on something else:
- the frame line at a corner (Tchépone (E) 115.40, Dong-Van (E) 114.60, Bac-Ninh (W) 115.40), or
- a printed kilometre grid line (these sheets also print the km grid, e.g. "680", "720", "1700 K"): Dong-Van (E) 114.80 and 25.80, Bac-Ninh (W) 115.20, Pho Bình Gia (W) 115.20 and 24.40, Poste du Lac 117.60, 118.00, 13.60.
So these are finder faults, not reference errors: the paper's reference count is not changed by them. S20 "outside" on these sheets is a false alarm, and the frame-from-ticks disagreements above are the same fault.
**The finder's weak point is now clear:** it takes the strongest ink stroke near the expected place, and on sheets that print a km grid, a grid line or the frame line is often stronger than the short grade tick. The printed grade label sits on its tick; locating the tick from the label (text box) would avoid both decoys. That is the fix to test next, under its own rule.
