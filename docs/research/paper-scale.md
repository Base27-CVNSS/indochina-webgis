# The error on the paper: what the scale allows, and shift against drawing (plan, 15 December 2026, before the numbers)

**Why.** Metres alone do not say how much of the error a 1:100,000 drawing must have. 1 mm on paper is 100 m.
**Data.** The clicks, samples, groups and weights of `accuracy-all.md`, public placement. All clicks were scored before: development.
No pass mark. Yardstick, not a mark: the US standard of 1947 (90% of clear points within 1/50 inch, 0.51 mm, 51 m here).

1. **Shares on paper.** Share of points within 0.5, 1, 2 and 5 mm. A group counts by its public sheets, a sheet once (its points
   share its weight). Sheets with 2 points or more. Also the 90th percentile of points.
2. **Shift against drawing.** Two points of one sheet share its shift; the distance between their two offsets does not contain it.
   For two points with independent errors and no shift, that distance is about 1.41 times one point's error. So
   - *local error* of a point = median distance between offsets of pairs on one sheet / 1.41 (same weights);
   - *common part of a sheet*: squared, the covariance of the offsets of pairs (mean over pairs of the dot product), as a share
     of the mean squared offset. Means are driven by the few far sheets, so it is also given for sheets with no point over 600 m.
   The local error holds the drawing, the click and the imagery. The clicks' own repeats (median distance, / 1.41) are its floor.
3. All versions: as scored, and without all doubted clicks. 95% intervals: 10,000 resamples of sheets within groups, seed 561.

## Result (15 December 2026; D; `river-check/paper-scale.json`)

| Edition, version | Points | 0.5 mm | 1 mm | 2 mm | 5 mm | Median point | 9 in 10 | Local error | Common part |
|---|---|---|---|---|---|---|---|---|---|
| 2nd, as scored | 146 | 4% | 23% | 49% | 82% | 202 m | 1,233 m | 219 m (189-260) | 11% (-5 to 39) |
| 2nd, without doubted | 134 | 5% | 24% | 53% | 88% | 187 m | 627 m | 192 m | 27% (3-63) |
| 2nd, sheets with no point over 600 m | 96 | 5% | 31% | 62% | 99% | 139 m | 411 m | 183 m | 9% (-8 to 26) |
| 1st, as scored | 200 | 10% | 25% | 61% | 81% | 166 m | 797 m | 176 m (141-281) | 5% (-3 to 13) |
| 1st, without doubted | 184 | 10% | 26% | 65% | 85% | 161 m | 620 m | 167 m | 4% (-7 to 17) |
| 1st, sheets with no point over 600 m | 117 | 11% | 29% | 78% | 97% | 139 m | 301 m | 117 m | 23% (5-39) |

- The error is inside the sheets: the local error is as large as the whole. Moving sheets as blocks gains little.
- Floor: repeated clicks differ by 59 m (median of 33, `river-v2.md`), so about 42 m a click. A map that met the US standard
  could not be shown to meet it with these clicks.

## After the first edition was rewritten (15 December 2026; D)
1st edition, all points as scored (200): within 0.5 / 1 / 2 / 5 mm 7% (3-12) / 30% (22-38) / 62% (54-71) / 81% (75-87);
point median 158 m (131-196); local error 176 m (129-267); common sheet shift 4% (-4 to 12) of squared error.
Second edition unchanged.
