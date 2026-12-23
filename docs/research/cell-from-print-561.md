# 2nd edition: find the cell from the printed grade labels alone (rule, 16 December 2026, before any strip is fetched)

**Question.** Can the machine say which cell a sheet fills without being told what the catalogue says? Today the tick reader is given the expected label and only accepts or refuses it.

**Method.**
1. Cut two strips just outside the neatline, along the top (longitude) and the left side (latitude), at full resolution, from the refined corners. The strips depend on the corners only.
2. Find every row of glyphs in a strip. The frozen reader (v3) scores all legal labels of that axis; a label counts as read when its best value beats every rival by 3 and the free reading by -1, the cut-offs already in use. No expected value is given.
3. Try every standard cell (37.5 by 50 km) of the lattice over the whole of Indochina. The four corners and the cell give each reading a predicted longitude or latitude. A reading agrees when it lies within 0.015 grade (about 1.5 km; neighbouring labels are 0.1 apart).
4. Answer the cell with the most agreeing readings if it has at least 2 on each axis and at least 2 more in all than any other cell. Otherwise no answer.
The catalogue is used only to score.

**Sheets.** Drawn with seed 20261216. Development: 8 sheets the reader was trained on. Test: 30 sheets it never saw, among those now placed with a standard frame. Also: the 7 known misfiled sheets of this edition, and the 6 that nothing in print supported (`print-support-561.md`), as far as their frames are standard.
Method details may change on the 8 only. Then it is frozen and the rest is scored once.

**Marks (the 30).** (a) no wrong cell; (b) an answer on at least 24 (80%).
**Marks (misfiled).** (c) none put in its catalogue cell. The number put in the true cell is reported.
Truth for the 30 is the cell in the reference run, which the print or the diagram supports. The reader gave part of that support, so a wrong agreement is possible in principle; the cells of the lattice differ by four labels or more.

**Limits.** The corners are still saved ones. Odd frames are out of scope. 30 sheets with no error would bound the wrong answers at 9.5% (one-sided 95%).
**Cost.** Tile host only, at most 2,000 requests; counted first.

## Frozen before the test (16 December)
Changed on the 8 development sheets only: labels alone answered 4 of 8 (no error), because northern plates print a grade label only every 0.2 and stack the latitudes, which the reader cannot read.
The same strips print **kilometre numbers** (520, 530 ... and 1600K at the corners). They are now read by PP-OCRv5 (settings `margin-v1`, pieces of 900 px) and vote too: a whole number of tens, or any number followed by K; it agrees when it lies within 0.6 km of the place the cell gives it. Each value counts once.
The answer rule is unchanged. Development: 8 of 8 in the true cell, at least 2 readings ahead.
No test strip had been read when this was committed.

## Result (16 December 2026, scored once): all marks met

| Set | Sheets | True cell | No answer | Wrong |
|---|---|---|---|---|
| Test: never seen by the label reader | 30 | **30** | 0 | **0** |
| Known misfiled | 7 | **7** | 0 | 0 (none in its catalogue cell) |
| Nothing in print had supported them | 6 | 5 | 1 (Dô-Son (W), one column reading) | 0 |

- 0 wrong of 30: one-sided 95% bound 9.5%. An answer on 30 of 30: at least 90.5%.
- The machine finds each misfiled sheet's place by itself. The catalogue is not used at all, except to score.
- The six got their reading from the kilometre numbers, which the earlier readers did not use here. Five can be placed on their own print again.
- Requests to the tile host: 1,426.

**Limits.** The 30 were drawn from sheets already placed, so already supported by the print; sheets with worn or cut margins are under-represented. Standard frames only. Corners are the saved ones. The 7 misfiled sheets were known before.
**Not wired.** The pipeline still starts from the catalogue. Next: run it on the rest of the edition (tile fetch, needs a yes).
