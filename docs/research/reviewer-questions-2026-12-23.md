# Two questions a reviewer will ask (rule, 23 Dec 2026, written before the two comparisons were run)

The errors of single sheets, and that photo sheets of Cambodia and southern Laos are far off, were known when this was written. The two comparisons below had not been made. No new clicks, no new readings: saved data only. Script: `work/placement/score/reviewer-questions/ask.py`.

## A. Which is noisier, the check points or the automatic measure?
Three readings of the displacement of a whole sheet (east, north, after the shift): the check points (mean of 2-3), rivers alone, relief alone. Set: sheets that have all three. For each pair, the median distance between the two readings. If the errors of the three are independent, squared distances add, so the noise of one is half of (its two pairs minus the third pair), in squares. Bootstrap over sheets, 5,000.
- **Answered** if the 95% interval of the points' noise lies wholly above, or wholly below, those of both rivers and relief. Otherwise **not settled**.
- What it cannot show: an error that all three share; and part of the points' "noise" is real, since 2-3 places do not stand for a sheet whose drawing varies.

## B. Photographs or region?
The same ground was drawn in both editions. A pair: a second-edition sheet and the first-edition sheet that covers most of it (at least half of its 12 km squares have a square of the other within 3.5 km), both measured automatically. Same ground, same modern data, same terrain; only the drawing differs.
- **Group P:** second edition drawn wholly or partly from the photographs of 1945-1950 (note classes of Section S7), first edition not naming photographs.
- **Control:** second edition from the later photographs or a ground survey, same condition.
- Value: error of the second-edition sheet minus error of the first-edition sheet, from the readings on the common ground; and the two error counts over 600 m.
- **Region ruled out as the whole cause** if, in Cambodia and southern Laos, there are at least 10 pairs in P, the second edition is worse in at least three quarters of them (one-sided sign test p < .05), and the first edition is over 600 m on at most a tenth. **Region stands** if the first edition is over 600 m on at least a third. Otherwise **not settled**. Fewer than 10 pairs: no verdict.
- What it cannot show: date, scale, agency and use of the photographs still change together; neighbouring pairs are not independent, so the p value is a guide.

## Result (23 Dec 2026)
- **A: not settled.** 274 sheets. Pairs: points-rivers 111 m, points-relief 152 m, rivers-relief 85 m. Noise if independent: points 119 (105-134), relief 94 (81-112), rivers -41 (impossible), so the errors are not independent; intervals of points and relief overlap.
- **B: no verdict.** 0 pairs in Cambodia and southern Laos: 54 of the 58 photo sheets cover ground with no first-edition sheet in the archive (found after the result), the other 4 have one that could not be measured automatically. Controls: 21 pairs of ground surveys there, neither edition over 600 m; elsewhere 6 pairs with the photographs of 1945-1950, second edition worse on 3.
- So area and source are more closely tied than the article said; now stated in 5.3.4 and Supplement S7.
