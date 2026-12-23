# Does the map go on into the next sheet? (20 Dec 2026)

**Why.** Many sheets stop because too few grade ticks are read, though their corners are right. Tuệ's idea: ask the neighbours. Roads, rivers and contours that cross a sheet's edge must cross the next sheet's edge at the same place. That is a witness for the **cell** that reads no number and no catalogue. It cannot see a wrong origin, or a shift of under about 170 m.

**Method** (`scripts/placement/joins.py`). For each side, the ink just inside the map, carried out to the edge along five slants, at 2,400 points from corner to corner. Two edges agree by their correlation, with a shift of 8 points at most. A cell's score is the sum over the placed sheets around it, divided by the root of their number. Only the 348 sheets with side strips, and standard cells, can be tried.

**Built on** the placed sheets whose id is even: six ways of reading the edge were compared, each sheet in its own cell and in 60 wrong ones. The best: 99 of 140 right cells score above all but 4 of some 8,300 wrong ones.

## Rule, written before the other half is scored
- A cell **passes** with a score of 0.50 or more and at least 2 placed neighbours.
- **Mark, scored once on the odd half:** at most 1 in 1,000 wrong cells passes, and at least half of the right ones do.
- If met: a sheet stopped only by its ticks (S12, S20) is placed where its claimed cell passes and scores highest of all cells around it (two columns and one row each way, where a neighbour stands). The neighbours used are those the clean run placed itself.
- No pass means nothing: an empty edge, a forest or a later survey gives no score.

## Result on the odd half, scored once: both marks met
85 of 130 right cells pass (65%; at least half needed). 2 of 7,207 wrong ones do (0.03%; at most 0.1%). The step in the run (`vma_place/joins.py`) gives the same counts.

All 273 placed sheets of standard size: 173 clear match, 72 best in their own cell but weak, 8 no match in any cell, 20 with fewer than 2 neighbours. None fits clearly better in another cell.
