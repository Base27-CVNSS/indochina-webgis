# Can a sheet's error be estimated from its lineage or its neighbors? (rule, 15 December 2026, written before any score)

**Idea (Tuệ).** Estimate the map error by lineage or neighbor, and draw it as a heat map or as arrows, in more detail than Figure 4.
**Why it matters.** 212 public sheets have been measured on the ground. The map may color the other 344 only if their error can be predicted.

**Target.** Sheet error = median miss of its blind points. **Training:** every measured sheet of the edition except the one predicted.
**Scored on** the sheets not picked for a suspected error: the random and whole-group tests, plus the targeted test (random inside its groups). Each edition apart.

**Predictors**, each made without the sheet itself:
- **P0** one value for the edition (median of the others).
- **P1 survey:** 2nd edition, the printed note: ground survey, or not.
- **P2 missions:** 2nd edition, the median of sheets that cite a common air-photo mission; without one, P1.
- **P3 neighbors:** weighted mean of log error of measured sheets, Gaussian weight of 40 km, within 100 km; without one, P0.
- **P4 rivers:** 2nd edition, median length of the sheet's own river offsets (6 km windows, `bend/offsets.json`); without 3 windows, P1.
- **P5 other edition:** P3 made from the sheets of the other edition within 50 km.
- **P6 together:** linear fit of log error on P1, P3 and P4 (2nd) or P3 and P5 (1st), refitted without the sheet.

**Marks for a predictor to color unmeasured sheets:** rank correlation with the measured error at least 0.4, **and** area under the curve for "over 600 m" at
least 0.75, **and** a typical factor (median of |log error - log prediction|) at least 15% smaller than P0's. If several pass, the simplest is used.
If none passes, the map shows measured points and tested groups only, and leaves the rest gray.

**Arrows.** Do errors at nearby points on different sheets point the same way? Mean product of the two offsets over the mean square, by distance (0-15, 15-30,
30-60, 60-120 km), points over 1.5 km left out, interval from resampling sheets. Interpolated arrows may be drawn only where this is at least 0.5; otherwise arrows are drawn only at measured points.

**Limits.** Development: these points and the river offsets have been studied. Seven tries at one target flatter the best. P4 was partly used to choose some training sheets.

## Result (15 December 2026, development): rivers pass on the 2nd edition; lineage and neighbors alone do not; nothing passes on the 1st

236 sheets are measured (131 and 105), not 212 as written above; that figure left out the bend test.

| Predictor, 2nd edition (70 sheets scored, 8 over 600 m) | Rank correlation | Area under curve | Gain on P0 | |
|---|---|---|---|---|
| Needed | 0.40 | 0.75 | 15% | |
| P1 survey note | -0.18 | 0.55 | -3% | fail |
| P2 shared mission (only 8 sheets share one) | 0.00 | 0.60 | -4% | fail, hardly tested |
| P3 neighbors | 0.32 | 0.73 | -2% | fail |
| **P4 rivers** | **0.48** | **0.81** | **22%** | **pass** |
| P5 other edition | 0.13 | 0.30 | 1% | fail |
| P6 together | 0.39 | 0.78 | 18% | fails by 0.01 |

1st edition (85 scored, 6 over 600 m): neighbors 0.27 / 0.69 / -25%, other edition 0.12 / 0.78 / -22%, together 0.18 / 0.76 / -18%: all fail. It has no river grid of this kind yet.
P1 takes one of two values, and leaving a sheet out pushes its own group's value the other way, so its negative rank is an artifact. (P2 was rerun once: the first run
read the cards by the wrong key and matched no sheet. No other number changed.)

**What a river class means on the ground** (2nd edition, sheets scored):

| Rivers read | Public sheets | Scored | Measured median | Over 600 m |
|---|---|---|---|---|
| up to 200 m | 224 | 45 | 165 m | 2 |
| 200-400 m | 31 | 7 | 315 m | 1 |
| 400-600 m | 12 | 7 | 426 m | 1 |
| over 600 m | 49 | 8 | 615 m | 4 |
| too few rivers | 21 | 3 | 140 m | 0 |

**Same direction at nearby points of different sheets.** 2nd edition: 0.95 within 15 km (interval -0.16 to 2.27, 11 pairs), 0.74 at 15-30 km (0.25 to 1.35), 0.32 at 30-60 km,
0.17 at 60-120 km. 1st edition: about 0 at every distance. So errors in the 2nd edition run together over some 30 km, but the intervals are wide: too weak to
interpolate arrows between ground points. River arrows are measured, not interpolated. At single points the river arrow is a rough guide: size correlates at 0.40 (165 points), and
on 19 of the 31 points over 600 m it lies within 45 degrees of the measured error.

**The map** (`error-map.png`, 2nd edition; `error_map_fig.py`). The large errors are not scattered. They lie in southern Laos and north-east and northern Cambodia, with a second patch on the Cambodian coast; nearly
all of Vietnam reads under 400 m. Arrows are medians of 15 km cells whose windows agree within 300 m. After seeing the first
drawing, 35 lone arrows over 600 m that no neighbor within 25 km supported were turned into crosses.

**Limits.** Development. Many ground points in the red area were placed there because rivers had flagged it, so the dots do not prove the map by themselves; only the 70 scored sheets do. Rivers
misread a sheet in both directions: 2 of 45 "good" sheets were over 600 m, and 4 of 8 "bad" ones were not. Say "estimated from rivers", never "measured".
