# Targeted blind test: the sheets we know least about (rule, 15 December 2026, written before the draw)

**Question.** Where are the public sheets that earlier blind tests left out, and how far off are they? Review round 10 found
that 60 public sheets keep an operator's placement, not the run's, and that the paper does not say how good they are.
Tuệ asked for a sample by series, lineage, twin and position, chosen by strategy to save clicks.

**What was known when this was written.** Coverage and scores of all earlier clicks, by group. The group sizes below come from
a calculation on those scores: each extra sheet goes where it lowers the uncertainty of the share over 600 m the most. It assumes
half a bad sheet in a group with none scored, so the weight on operator sheets reflects ignorance, not evidence.

## Sample: 36 sheets
Placements tested: the live public ones (`live-compare/live.json`, 15 December, after both editions were rewritten).
Eligible: public, and not shown in `blind-561`, `harm-test-325`, `grid-test-325`, `blind-mixed`, `blind-print`, `blind-flags`,
`blind-neighbours`, `blind-windows` or `blind-bend`. A sheet shown only in the early check `first-325` stays eligible.

| Group | Sheets | Spares |
|---|---|---|
| 1st edition, operator's placement | 15 | 4 |
| 2nd edition, operator's placement | 6 | 2 |
| 2nd edition, run, warned by rule | 11 | 3 |
| 2nd edition, run, not checked ("rest") | 4 | 2 |

The groups that already score well (2nd edition passed, 1st edition from the print) get none. Typed and twin sheets were all shown.
Within a group the sheets are put in order by latitude band (20, 16 and 13 N), side (105 E), survey type on the print and twin
verdict. Then every k-th is taken from a random start (seed "targeted1"). So each sheet of a group has the same known chance, and the sample is spread
over position, lineage and twin. These three are for spread only: the samples are too small to compare them.
A sheet left with fewer than 2 points is replaced by the next spare of its group.

## The sitting
The `blind_harm_325` page: TODAY moved 0.8-2.0 km at random for every point, names hidden, one repeat after every 6
finished sheets, up to 5. More than one repeat over 500 m apart voids the sitting.
**New: a sheet ends after two points if both misses are at most 600 m, or both over.** The third point could not change the sheet's side of
600 m. The page says nothing about which side. The sheet miss is the median of its points, so for two points their mean;
it is rougher than a median of three.

## Marks
**One verdict, on the 21 operator sheets of both editions together:** median sheet miss at most 300 m; upper end of its 95% bootstrap interval
at most 400 m; at most 20% of scored sheets over 600 m (4 of 21). No verdict with fewer than 17 scored.
Chance that at most 4 of 21 are over 600 m: 95% if the true share is 10%, 59% at 20%, 20% at 30%. So a pass is weak evidence.
**Warned and "rest" sheets: estimates with intervals, no verdict.** Sheets left are also counted as over 600 m, beside.

## The estimate for each edition
Earlier tests took some sheets because they looked bad, so the unclicked ones are milder and the two must not be pooled as one sample. In
the four groups above, every sheet already scored stands for itself only, and the new sample stands for the eligible sheets. In the other groups the
earlier random samples stand for the group, as in Table 4. Sheets shown and not scored are reported as not measured.
Intervals: 10,000 bootstrap resamples within groups; scored sheets that stand for themselves stay fixed. The estimate is
labelled development, like Table 4.

## Limits
One operator, who has seen earlier results and the group sizes. This test cannot divide the error between drawing and matching; that
needs the second person. The rule is dated by a local commit, not by a third party.

## Results (15 December, scored once; `work/indochine-100k/blind-targeted/score.json`): PASS on the operator sheets

37 sheets shown, 36 scored, 81 points, about 36 active minutes. One "rest" sheet, Tri Binh (E), was left and replaced by its spare.

| Group | Scored | Median (95% interval) | Over 600 m (exact 95% interval) |
|---|---|---|---|
| **Operator sheets, both editions (the verdict)** | 21 | **130 m (85-159)** | **1 (0-24%)** |
| 1st edition, operator | 15 | 130 m (109-168) | 1 (0-32%) |
| 2nd edition, operator | 6 | 112 m (66-163) | 0 (0-46%) |
| 2nd edition, run, warned | 11 | 176 m (79-339) | 2 (2-52%) |
| 2nd edition, run, not checked | 4, 1 left | 169 m (34-415) | 0; 1 of 5 with the left sheet |

Over 600 m: Vang-Vieng (E) 3,638 m (operator, 1st edition, no warning), Russey Chrum (W) 4,736 m, Phnom Leach (E) 2,786 m.
**Repeats:** 17, 68, 71, 11, 45 m. None void.

**Each edition (development; every public sheet now belongs to a scored group):** 1st 141 m (120-171), 6% over 600 m (1-12), all 219 sheets
rather than 188. 2nd 186 m (165-233), 16% over 600 m (12-22), against 12% (4-19) in Table 4. The rise
comes with the new method as well as the new clicks: 76 sheets, many tested because they looked bad, now stand for themselves.

**After the score (diagnostic, changes nothing).** 12 of the 81 points miss by more than 600 m, five of them by 4.7-8.6 km. On
several sheets a far point sits beside near ones (Sop Cop (W) 8,645, 181, 95 m; Muong Son (E) 21, 7,125, 45 m), and the two far points of
Russey Chrum (W) and of Phnom Leach (E) miss in different directions. On Sop Cop (W) and Muong Son (E) the river check puts the sheet within 70 m. A wrong match by the operator
is the likelier reading there, not shown. A repeat cannot reveal it. So these points belong in the second person's set.
The page's optional key for the kind of feature was not used, so the points cannot be split by kind.
With two points a sheet, one wrong match can decide a sheet's miss only if the other point is also over 600 m, as on Vang-Vieng (E) (6,329 and 947 m).

**Automatic referee on these points (development, after the score; `click_referee_targeted.py`, rule and code of `click-referee.md` unchanged).** On the 62 points
within 300 m it speaks on 12 and calls all 12 right. Of the 12 points over 600 m it settles one: Muong Son (E), **wrong click**
(rivers and hills both put the sheet within 70 m). One witness alone, so no verdict: rivers put Phan-Thiet (W) in place (0 m); hills put
Sop Cop (W) (130 m) and Phnom Leach (E) (190 m) in place; rivers put Russey Chrum (W) about 0.8-1.1 km off, not 5-6. Nothing usable on Vang-Vieng (E),
Bun-Tai (E), Luân Châu and Thât-Khê (E). It searches 6 km each way, so it could not confirm a miss beyond that (Sop Cop (W), Muong Son (E)). No score changes.
Tuệ thinks these far points are more likely wrong clicks, and has no second person to ask (15 December).
