# Analyses asked by review round 9 (plan, 15 December 2026, written before any number)

All development: data already held, no click, no fetch, nothing moved. They qualify or extend the article; none flips a verdict.
Script: `scripts/indochine100k/review_r9.py` -> `work/indochine-100k/river-check/review-r9.json`.

1. **Known ellipsoid change plus one shift, against one shift.** Field: Clarke 1880 to WGS 84 with a datum fixed at the survey's
   origin (as in `review-analyses-2026-12-10.md` §3), plus one constant east and north. Same number of fitted values as the
   translation. (a) Leave-one-out median error on the 119 relief sheets. Mark as before: worth adopting only if at least 10% lower.
   (b) The blind points of Table 4 rescored with it (weighted median sheet error), each edition, same pixels. Reported whatever it gives;
   no placement changes on it.
2. **Offset between the editions on the same ground.** Same-cell pairs, both placed by the run. The 1/16 scans are matched as in
   the twin check, over +/- 10 pixels (about 1.4 km; amended from 12 before any number, for run time), peak refined by a parabola; whole sheet and four quarters.
   A match counts if its score is at least 0.0788 (the twin check's floor), the peak is inside the search, and no other peak more than
   3 pixels away reaches 80% of it. Check first: the first 60 answering first-edition sheets (amended from all, before any number, for run time), each moved by a known random offset (up to 600 m a side, seed 9);
   if the median recovery error is over 70 m (half a pixel), the result is not reported as a measurement.
   Reported: median and 90th percentile of the offset, whole sheets and quarters, with how many answered. Limit: the second edition
   may copy the first, so agreement is not accuracy; pairs that differ too much to match drop out.
3. **Planted moves of two cells, second edition.** As `plant_test7_561.py`, with +/- 2 cells east-west (2 half-sheets) and north-south.
   Count per sheet and per plant.
4. **Positive support for the cell, second edition.** Of the 311 placed: (a) the assembly diagram gives the catalogue's cell; (b) at least one
   printed tick accepted on each axis; (c) a or b; (d) none. One tick fixes a value, not the half, so (b) is support, not proof.
5. **The correction alone.** Blind points of both editions, same frames, with and without 514 m east, 27 m south.
6. **A second scorer.** The print-alone test rescored by code written apart from the scorer (geodesic distance; own reading of the
   annotation; no shared function). Agreement within 5 m on every sheet, or the difference is explained.
7. **Warned and unwarned public sheets** by edition: sheets, tested at random, over 600 m.
