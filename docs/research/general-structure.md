# One structure in place of many rules (21 Dec 2026)

**Question.** Can one decision rule replace the special rules, for both lists and every edge type?
**Answer.** Not as marked: it places **517 of 566**, and the line was 520 (the special rules place 529). No sheet moves. It takes 13 of 7,238 planted wrong prints; the old rules take 1,857 of 2,730 on the print-first sheets alone.
**So what.** It is the default on this branch since 21 Dec, by Tuệ's choice and though it missed its marks: one simple rule, and the sheets with one source go to a person (`look-12.md`). The old rules stay in the code, out of the run. The clean run's 488 is still the paper's number. Step 1 below has the result.

**Why.** The code has some 23 stop signals and nine later rules. In the clean run 10 of the signals fired, and 5 were ever the only reason for a stop. Most later rules mend one fault: **"cannot tell" was read as "wrong"**. Of the 13 catalogue-first sheets stopped by the tick check alone, the 9 with a reference were all within 16 m of it.

## Four parts
| Part | What it is | Here |
|---|---|---|
| **Claim** | (sheet, what, value, source). What: a frame, a cell, or an origin. None is trusted | catalogue, printed grades, printed km, a click |
| **Witness** | Takes a claim; answers *agrees*, *objects* or *cannot tell*. States what it reads, which error it can see, and its rate of wrong yeses on planted errors | ticks, km box, frame shape, neighbours' edges, neighbour diagram, relief |
| **Decision** | One rule, below | replaces `decide`, `second`, and the stops in `own_print` |
| **Series file** | Frame styles, units, cell size, projection, number forms, which witnesses apply | `profiles/series.json`, widened |

**The decision.** A claim is taken when (1) two sources that read *different things* agree, (2) none objects, (3) no other claim passes too. Else a person. Ticks, km numbers and printed grades all read the margin: together they are **one** source, and settle among themselves first. Silence is never a yes.

**Three errors, and who can see them**
| Error | Witnesses |
|---|---|
| Wrong frame or corner | frame shape, km box, ticks |
| Wrong cell | printed values, neighbours' edges, diagram |
| Displaced content, wrong origin | relief, rivers. **Neighbours cannot:** they may be displaced together |

## Where today's rules go
| Today | Becomes |
|---|---|
| Outermost corner, empty border | two lines in the series file: which line is the edge on an open side |
| Leaning frame, S10, S11b, S21, S22 | the frame witnesses |
| S7, S12, S18, S19, S20; the cell the print names; printed km; the neighbours | claims and cell witnesses, under the one rule |
| Number forms (kms, 654K,500) | the series file |
| S3, S8 | no claim was made: a person |

## First test, before the build
The rule alone on the 348 catalogue-first sheets gave the same answer on 346 (script at commit `7d3c2c84`, since replaced by `score/general.py`).

## Step 1, built: failed as marked
Code: `vma_place/witnesses.py` (12 witnesses), `judge.py` (claims and the decision), `edges.py` (neighbours). Saved answers of all 566 sheets, not a full run. Score: `work/placement/score/general.py`, output in `general-structure-score.txt`.

| Mark, set before | Result | |
|---|---|---|
| At least 520 of the 529 placed | 516 of them, and 1 new: 517 | **missed** |
| No sheet elsewhere | all 516 within 13.3 m of the old place, median 3.0 m | met |
| No planted error that the old rules catch | 1: Phu-Gia. The old rules stop that sheet with or without the plant | **missed** |

**The 13 that go to a person.** Eleven print-first sheets where only the margin says where they lie: Hon-Gio, Phu-Diên (E), Cap Pak-Loung, Plaine des Jarres (E), Soukhouma, Xieng-Khouang (W), Pnom Koulen (E), Vang-Vieng (E), Kralanh (E), Ma-Li-Po, Xieng-Thouang (E). Two catalogue-first: Than-Poun (W), where the margin's readings disagree, and Siem Réap (E), where the diagram objects. Nothing here shows that their old places are wrong.

**The one new sheet,** Phu-Gia, rests on two printed numbers and its title. It is also the sheet that takes a planted error. Look at it before counting it.

**Planted errors.** One source is made wrong by one or two cells, with every witness that reads it. Who can read what is taken from the saved answers; nothing was read again from a changed picture.
| Wrong source | Planted | Taken | To a person | Right cell kept |
|---|---|---|---|---|
| Catalogue | 7,238 | 0 | 2,987 | 4,251 |
| Print | 7,238 | 13 | 7,211 | 14 |

All 13 are print-first sheets where the title is the second source. Nine of them are half a sheet off: a title cannot tell the west half from the east half. One corner moved by 60 px: 8,272 of 8,272 caught, and 517 of 517 unmoved pass.

**A new witness, the title.** A place with the sheet's name lies on the sheet (GeoNames, CC BY 4.0, and sheets of the same name in the other list). It reads the same thing as the catalogue, so the two are one source. It was added after seeing that 22 print-first sheets rested on the print alone, and its limits (3 places at most, 4 km) were chosen with the sheets in view.

## Step 2: without each witness
Placed, from 517: catalogue 479, title 504, grades 511, ticks 504, **km 327**, neighbours 510, diagram 516, shape 522, km box 519, open side, ruler and whole scan 517. No sheet goes elsewhere in any of them. This weighs the saved claims again; it does not make new ones. "No change" does not show that a witness is useless: the planted corners rest on the shape.

**What this does not show.** The rule was written with these sheets in view. Neighbours were asked only for catalogue-first sheets that the first pass stopped: the print-first sheets have no pictures of their sides. The displaced-content error is not in this decision.

## What the literature says
From a search that read abstracts and parts of three papers, none in full: open the papers before citing them.
- **For:** settings per series (Mapping the Edge; Gede and Varga 2021); stopping with a stated risk (Geifman and El-Yaniv 2017); letting one strong objection win (robust pose graphs, Agarwal et al. 2013); planted errors with a bound for none missed (Hanley and Lippman-Hand 1983).
- **Against:** methods that add up weak evidence need independent sources (Ratner et al. 2017; Li et al. 2015). Hence "different things read", not "different names". Learned weights need far more errors than we have. Hence a count.
- **Not found:** a tool moved to a second series with numbers; a placement checked by the map going on into the next sheet.

## Order of work, each with its stop
1. *(done, two of three marks missed)* **Build it beside the old code**, both routes. Stop if it places fewer than 520 of the 529, or any sheet elsewhere, or takes a planted error that the old rules catch.
2. *(done)* **Take each witness out in turn.** Shows which the result rests on.
3. **Another series: the 1:25,000 sheets**, with a new series file only. Every line of code that has to change is counted and reported. This is the test of "expandable".
4. Then the old rules go to `_retired`, and the one full run.
