# The automatic error measure: rivers and relief, tested without clicks (rule, 22 December 2026, written before any reading on the current positions)

**Question.** Can rivers and relief measure how far each placed sheet lies from the ground, well enough that clicks are needed only where they fail, and can that be shown without using clicks as the yardstick?

**Readings.** `river_bend.one`, unchanged (12 km squares every 6 km, drawn blue lines against OpenStreetMap waterways, drawn relief against the Copernicus elevation model, search up to 6 km). A reading is the map's displacement at that square, (east, north) in metres: positive east means the map lies east of the ground (from `click_referee.match`: returned (R - px, py - R) cells). Positions: the 566 annotations loaded to the site on 21 December (`work/placement/publish-tied/new/`), plus the 9 records added on 22 December and placed automatically in the trial (`all-581-trial`). Pictures: the saved 1,272 px pictures the check used before (`river_check.pictures()`; the 9 from the check of 22 December).

**Support** (as `error_map2.estimates`, unchanged): a reading counts if at least two other readings, of either kind and on any sheet of the same edition, within 9 km, lie within 500 m of it.

**The measure.** A sheet is *measured automatically* if it has at least 3 supported readings and at least half of its readings are supported. Its error is the median length of its supported readings; its direction is the median of their east and north parts; its interval is the 5th to 95th percentile of the median length over 1,000 bootstrap draws of its supported readings (seed 0). Every other sheet is *not measurable automatically* and goes to a person.

**Tests, none of which uses a click.**
1. **Planted shifts.** 40 sheets drawn at random from those measured automatically (`random.Random("auto-measure").sample(sorted ids, 40)`). Each is shifted by 300, 600 and 1,000 m in one direction drawn with the same generator, by moving every control point of its annotation; it is read again, and support is recomputed with its own readings replaced. Recovery: the change in its median (east, north) lies within 150 m of the planted shift. **Mark: recovered on at least 80% of the 120 cases, and still measurable on at least 80%.**
2. **Rivers against relief.** On sheets with at least 3 supported readings of each kind, the distance between the river median vector and the relief median vector. **Mark: median distance at most 200 m.** Both read different things, so agreement is evidence that both measure the map.
3. **The origin.** The median (east, north) of all supported readings of the series, after the shift already applied. **Mark: within 60 m of zero.**
4. **Leave one out** (reported, no mark): each supported reading against the median of the other supported readings of its sheet.
5. **Against the clicks** (reported, no mark; neither is the truth): on sheets measured both ways, the two errors side by side, and the sheets where they differ by more than 300 m listed.

**If tests 1–3 pass:** the paper's error on the ground comes from this measure where it reaches, and from clicks only on the rest, reported with their known noise. **If any fails:** the measure stays a sort, as now, and the paper says why.

**Limits.** Rivers move; relief is drawn by hand and generalised; flat ground gives few relief readings. The matcher and the support rule were developed on this series and scored against clicks before (error-map-2.md); the cut-offs here are fixed now, once, and are not changed after the score.

**Cost.** About 4 s a sheet; 575 sheets plus 120 planted reads, 2 workers, beside the L7014 training. Laptop only, saved pictures, no download.

## Result (22 December 2026, scored once, rule unchanged)

| Test | Mark | Result | |
|---|---|---|---|
| 1. Planted shifts 300/600/1000 m on 40 sheets | ≥80% recovered within 150 m and measurable | 116 of 120 recovered, 116 of 120 measurable | **PASS** |
| 2. Rivers against relief | median ≤200 m | 95 m on 406 sheets with both | **PASS** |
| 3. Series origin | within 60 m of zero | 1st edition 30 m, 2nd 0 m (23,366 supported readings) | **PASS** |
| 4. Leave one out | reported | median 81 m (1st), 90 m (2nd) | |
| 5. Against the clicks | reported | 135 sheets measured both ways: median 163 m by clicks, 108 m automatic; of 12 over 600 m by clicks, 7 also over 600 m automatic, 5 under 300 m; of 9 over 600 m automatic, 7 also by clicks; 20 differ by more than 300 m; 24 clicked sheets not measurable automatically (4 of them over 600 m by clicks) | |

**Measured automatically:** 472 of the 580 records (575 have a position; 5 referred sheets have none) (1st edition 167, 2nd 305). Median error 108 m (1st 95 m, 2nd 124 m); 32 over 600 m (1st 2, 2nd 30). 103 not measurable (too few supported readings).

**So what.** By the rule fixed beforehand, the paper's error on the ground now comes from this measure on the 472 sheets it reaches, and from clicks only on the rest. Clicks stay as a comparison, not the yardstick. Data: `S/am/score.json` (scratch), script `S/automeasure.py`; to be moved into `work/placement/score/` before the paper cites it.

**Completed for all 580 (22 Dec evening).** The five records placed last (Cao-Bang (W), Thakhek, Vientiane Ban Keun, 2nd edition, by degree lines; Ke-Bang (W), Muong Hun Xieng Hung (W), 1st edition, by a look in their printed cells) read with the same rule (`dl3/measure3.py`, `measure4.py`; results `work/placement/answers/degree-lines-3/`): Cao-Bang (W) measured 92 m; the other four not measurable (supported readings 15/31, 29/64, 3/7, 6/18). **Total: 473 of 580 measured automatically; 107 not measurable.** Median and the 32 over 600 m unchanged.
