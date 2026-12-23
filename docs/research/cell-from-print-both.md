# Both editions: the cell from the print alone, from scans already on this machine

Written 16 December 2026 before any sheet below was read this way. Follows `cell-from-print-561.md` (2nd edition, test passed 30 of 30).
**Question:** can the print give the cell of every sheet of both editions, using local copies only, and does it contradict any catalogue entry?

## Second edition
Method frozen as tested, on the tiles already in the cache; a missing tile stays blank. Blank gaps are new, so first a **check of the gaps**: the 51 sheets already read are read again with the tiles fetched today hidden. Mark: 0 wrong cells. Then the other 297 sheets once. A sheet with no answer may get its missing tiles later.

## First edition
Printed km values are unsigned distances from 115 G east and from 1,000 km south of the origin line, at the corners (K after the number; across values level, up values sideways); grades along the sides. Same lattice as the 2nd edition.
- Development: 20 sheets drawn at random (seed 20261217) among the placed standard sheets with four corners. Reading rules may change on these only.
- Test: every other placed standard sheet with four corners, once, after a commit.
- Answer rule as before: two agreeing values on each axis, two more in all than any other cell.
- Marks: (a) 0 wrong cells among the test sheets; (b) an answer on at least 60%. Known misfiled sheets and the sheets sent to a person are reported apart.
- False-origin sheets (four known) and odd frames are outside the method.

A sheet whose print gives a cell other than its catalogue cell is a **finding to look at**, not an error, until a look settles it. "Wrong" is judged against the placement in the reference run.
**Limit:** the 1st-edition placements rest partly on the same corner values (older reader), so agreement there is not fully independent; blind clicks support them separately.

## Before the test (16 December)
**Check of the gaps, 2nd edition:** 26 of 51 in the true cell, 25 no answer, 0 wrong. Mark met; gaps cost answers, not errors.
**1st edition, frozen on the 20 development sheets:** 16 true cell, 4 no answer, 0 wrong. The true cell led on all 20. Fixed there: corner numbers may belong to either axis (the two halves print them turned differently); minutes printed alone ("40'") count modulo one grade; a corner number that lost its K counts if it is a multiple of 50 within 130 px of the corner.
No test sheet had been read when this was committed. No network.

## Result (16 December, scored once)

**1st edition, 154 test sheets: PASSED both marks.** 119 in the true cell (77%), 35 no answer, **0 wrong** (95% upper bound 2.5%). Mark (a) 0 wrong: met. Mark (b) answer on ≥60%: met.

**1st edition, 31 sheets sent to a person** (reported apart): 7 standard sheets put in their true cell, 4 no answer. On the 20 odd sheets (no true cell from a standard frame), 8 answers: one agrees with the catalogue (Cao-Bang (E)) and **all seven that disagree with the catalogue are known catalogue errors, each put in the cell the holder report gives as true**: the three swapped half pairs Vang-Vieng (W/E), Xieng-Khouang (W) / Xieng-Thouang (E), Phu-Diên (E), plus Kralanh (E) (75 km west) and Pnom Koulen (E) (75 km east). So the print alone finds the misfiled 1st-edition sheets too.

**2nd edition, the other 297 sheets (local tiles only, blanks where a tile is missing):** 141 standard + 4 odd sheets in the placed cell, 3 odd sheets in the catalogue cell (Lang Son (E), Savannakhet, Keng Kabao: their placed frame is slightly off the lattice, so it cannot equal a lattice cell; print and catalogue agree), 149 no answer, **0 disagreements with the placement or the catalogue**. Nothing new to look at.

**Missing tiles for the 149 unanswered 2nd-edition sheets:** 7,487 of 12,786 edge tiles (tiles.maparchive.vn via R2). Not fetched: over the 2,000-request step limit, so it waits on Tuệ.

## The 149 unanswered 2nd-edition sheets, after the fetch (16 December, Tuệ's yes)

7,490 requests to tiles.maparchive.vn; every strip complete. Same frozen method, scored once (set `rest2`).

- 106 in the placed cell (100 standard, 6 odd), 42 no answer (11 standard, 31 odd), **1 in another cell: Phu Diên Châu (W)**, 100 km south of the placement and the catalogue, on 4 latitude and 4 longitude readings that agree (tick reader and PP-OCR both read 20.1-20.5 G).
- This sheet is a **known misprint**: its side latitudes are printed one grade low (`20g10`, `20g20` where 21.1, 21.2 belong); its placement was checked 5 Dec (`tick-blind-gate.md`) and passes the river check. So the print vote read the print correctly and the print is wrong.

**Whole 2nd edition, the 297 sheets outside the earlier test:** 255 answered (86%): 254 agree with the placement or (3 off-lattice odd frames) the catalogue, 1 misprint. 42 no answer.

**So what for wiring:** a sheet can carry a misprinted grade, as Thakhek did on the 1st edition. The print vote must not move a sheet against the catalogue on its own. Rule for the pipeline: print and catalogue agree → place; disagree → to a person with both cells shown (the misfiled sheets and the misprints both land there, and both are worth a look).
