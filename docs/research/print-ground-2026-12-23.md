# Placing the 1:100,000 from its own print, checked on the ground, without the catalogue (rule, 23 Dec 2026)

Written before any candidate below was measured. Tuệ asked whether the catalogue is needed at all.

**Question.** If the catalogue is taken out, can the print give the cell and the ground (rivers and relief, the automatic measure) confirm it, without placing a sheet in a wrong cell?

**Why.** In the final run (`modules-2026-12-23-a`) the catalogue is one of the two agreeing sources for 518 of the 525 placed sheets whose sources are in the verdict (`final-rerun-result-2026-12-23.md`). A method that needs no catalogue would carry to series that have none.

## The rule (fixed now)

Inputs, all from the final run and the automatic measure; nothing new is read from the print.
- **Candidates.** For each of the 580 records: the claims in its verdict record that come from the print (`from` holds "printed km" or "printed grades"), and that no print-side witness objects to. Print-side witnesses: `cell_lines, grades, km, km_box, open_side, ruler, scale, shape, ticks, whole_scan`. Not used: `catalogue`, `title` and `diagram` (all three look names up in the catalogue), and `neighbours` (it uses other sheets' placements).
- **Position of a candidate.** Its frame through `final.position` with the sheet's found corners (the second look's where it has one), as a published placement is made. If the nine points lie within 50 m of the published ones, the sheet's existing readings are used; otherwise its rivers and relief are read again at the candidate's position with the measure's own code (`automeasure.one`).
- **Ground witness.** The measure as fixed (`auto-measure.md`), with the sheet's readings replaced by the candidate's and every other sheet as published. A candidate is **confirmed** if the sheet is measured and its error is at most 600 m.
- **Decision.** Exactly one candidate confirmed: placed there. None: to a person. Two or more (frames more than 2 km apart, as `judge.SAME`): to a person. A sheet with no candidate, or a corner not found, goes to a person.

**Planted wrong cells.** 40 sheets drawn from those the rule places (`random.Random("print-ground").sample(sorted placed, 40)`), each moved to its four edge neighbours (frame moved by its own width east and west, its own height north and south), read and measured as above: 160 plants.

**Marks.**
- **M1** no sheet is placed in a cell other than its published one (frames more than 2 km apart).
- **M2** no planted wrong cell is confirmed (0 of 160).
- Reported, with no bar: sheets placed (against the 533 of the paper), by edge; why the rest go to a person; how many placed sheets had more than one candidate (where the ground chose among print readings).

**What it cannot show.** The published cells come from the catalogue and the print together, with help on 47; agreement with them is the test, so a sheet whose published cell is wrong would count against the rule. About one sheet in five has too few rivers or too little relief to be measured, so the rule cannot place it. The 32 measured sheets over 600 m are in the right cell but would go to a person.

## Result (23 Dec 2026)
Scored by `score/print_ground_fast.py` (same rule and readings; it gives the measure's own answer on 575 of 575 sheets in place), on the positions before the final shift (17 m). Ke-Bang (W), a second copy, left out of the counts.
- **Wrong cells named by the print: 723 on 189 sheets, 0 confirmed**; one was measurable at all (6.3 km, 6 of 9 readings). Share of readings supported: median 0% there, 73% in the true cell.
- **Placed without the catalogue: 398 of 579** (single 160, double 238); 149 of them had more than one printed cell. **M1 met: none in another cell than the published one.**
- **M2 met (read later on 23 Dec, `score/print_ground_near.py`): 0 of 160 neighbour cells confirmed**, on 40 sheets (upper 95% bound 7.2% of sheets); one measurable, Tchépone (W) one cell west, 3.1 km off. Drawn from the 398 without Ke-Bang (W). An earlier version of this note skipped the 160 and called the 723 the harder kind. That was wrong: the 723 lie a median of 813 km away, five within 100 km.
