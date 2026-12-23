# Error budget of the public sheets (development; written before the numbers, 15 Dec 2026)

**Question.** How much of the ground error left after both corrections can be put down to the frame, a whole-sheet shift,
the person's matching, and normal drafting at 1:100,000? How much is left over?

**Points.** Those of `paper_scale.py` (random or whole-group blind tests, live positions, weighted to public sheets).

**Two views, both reported.**
1. *Typical point*: squares of medians. Far points hardly count. Component median squared / point median squared.
2. *All points*: mean squares, which add exactly for independent errors. Far points dominate. Component mean square / point mean square.

**Components.**
- Frame: printed against placed corner, 2nd edition, median 12 m, 90th percentile 25 m (mean square from the median, Rayleigh).
  Not measured the same way on the 1st edition; the same value is used and marked.
- Whole-sheet shift: mean product of two points' offsets on one sheet (as in `paper_scale.py`); it holds what is left of the
  origin, so the 43 m of the second round is not counted again. View 2 only.
- Person: every repeated point of every blind ground test on these two editions, distance between the two measurements / sqrt(2).
  View 1 uses the median of all pairs; view 2 the mean square of all pairs, far ones kept.
- Drafting: assumption, not a measurement. The 1947 US standard (90% of points within 50.8 m) read as a Rayleigh error, median 28 m.
- Left over: the rest. It holds the drawing beyond that standard, the imagery, and matches wrong the same way twice.

**Reading, fixed now.** "The person's matching does not explain most of the error" may be said only if the person's share is under
50% in both views, interval included. If it fails in view 2, the paper says that for far points the person's matching cannot be
separated from the drawing. "Finer corners would not help" may be said if the frame's share is under 5% in both views.

**Added before any share was computed.** On most pages the repeat shows the same mark on the old sheet, so the distance between the
two ground points is the change in the offset. In the registered repeat test (`repeat-561`) the person found the feature again on
both maps, so there the change in the measured offset is used (19 answered; the one "cannot tell" has no value and is named in the
text). `first-325` is an earlier ground check of the first edition with two repeats 3-7 km apart; it stays in, and the result
without it is shown beside.

## Result (15 December 2026; `error_budget.py` -> `river-check/error-budget.json`)
65 repeats, median 61 m (43 m a click), 4 over 500 m. Share of the squared error, %, with 95% bootstrap intervals.

| | Frame | Sheet shift | Person | Drafting (assumed) | Left over |
|---|---|---|---|---|---|
| 2nd, typical point (202 m) | 0.4 (0.2-0.7) | - | 5 (2-9) | 2 (1-4) | 93 (87-96) |
| 1st, typical point (158 m) | 0.6 (0.4-0.9) | - | 8 (4-14) | 3 (2-5) | 89 (82-93) |
| 2nd, all points (rms 889 m) | <0.1 | 11 (-5 to 38) | 64 (1-271) | 0.1 | not determined |
| 1st, all points (rms 671 m) | <0.1 | 4 (-4 to 11) | 112 (2-392) | 0.2 | not determined |

Without `first-325` (repeats 3.2 and 7.3 km apart) the person's share of all points is 1% and 2%: two repeats decide it.

**Reading by the rule fixed above.** Frame: under 5% in both views, so finer corners would not help. Person: under 50% for a
typical point, not for all points, so **"the person's matching does not explain most of the error" may be said of the typical
point only**. For far points the matching cannot be separated from the drawing with these repeats.
The hand sketch given before (88% and 78% left over) counted the 43 m origin remainder as well; it is replaced by this table.
The intervals cover the sampling of sheets and repeats, not the assumptions (Rayleigh, the 1947 standard, the frame value on the 1st edition).
