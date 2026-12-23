# Plan: the clean run on the modules (20 Dec 2026, draft for Tuệ; nothing started)

**Why.** The paper needs one number from one run. Today's 488 of 566 adds up module runs made while the methods were still changing. The rules of `clean-run-protocol.md` stay; this page says what is different now that the modules do the work.

**The run.** All 566 sheets, from the saved scans, one commit, one empty results folder, every module once. Nothing already computed is read.

## Marks (the old ones, none moved)
| | Mark | Where we stand on seen sheets |
|---|---|---|
| Placed without a person | at least **455** of 566; killed under 383 | 488 |
| Agrees with the reference run | at least **99%** of the sheets in both within 100 m | **460 of 466 = 98.7%: would fail** |

The 5 odd sheets count as not placed. Results are given by edge: single 228, double 333, odd 5.

## Settle these before the run
**1. The reference has wrong corners.** All 6 sheets over 100 m have the same frame in km and differ at 7 corners: Mu-Gia (E) NE, Pho Bình Gia (W) SE, Pak-Hin-Boun (W) NE and SW, Borikhane (E) NE, Hon-Gio NW, Pak-Hin-Boun (E) NW. In the pictures looked at, the new corner is on the frame and the old one is not, but Claude looked knowing which was which.
- Pick: Tuệ clicks them blind, mixed with ordinary corners (about 24 corners, 5 minutes). Where the click is within 12 px of the new corner and over 12 px from the old one, the reference is put right before the run, and the paper says so. Where it is not, the sheet stays as it is and counts against us.
- The mark stays at 99%. We do not lower it.

**2. One position is written into the code by name.** Qui Nhon (E): its frame is typed in `grid_place_561.py`. That is a person's work. Pick: take the line out; the sheet goes to a person if the print does not settle it.

**3. Rough corners are a saved file.** They come from five models, each used only on sheets it did not train on. Pick: predict them again from the saved models and the 566 saved small pictures, and compare with the file. No training.

**4. Files that stay as inputs.** Scans; the catalogue's cells (a claim to check); the trained models (trained on people's labels, which is allowed); one scan scale measured on 262 sheets, kept in `aside-561.json`. That file also holds a hand list, which the run must not use: move the scale to its own file.

**5. The module's own edge label is used, not Tuệ's.** A person's answer may not steer the run. The results table uses the checked labels, and says where the two differ.

## Known gaps, stated and not fixed
- 120 double sheets still take their position from the catalogue and check it against the print; the other 213 take it from the print.
- The modules were built on these sheets. Only the 43 set aside were a test. So the run shows that the system works from start to end; it is not a blind accuracy figure.
- Wrong origin and displaced content are not checked sheet by sheet. One correction serves all; the river check is run beside, as a flag.

## Steps
| | Step | Time |
|---|---|---|
| a | Blind corner page; repair the reference | 5 minutes of Tuệ, plus building the page |
| b | Points 2, 3, 4 in code; module tests; a trial on 12 sheets (5 single, 5 double, 2 odd) in an empty folder, results thrown away | no long run |
| c | Commit; write its id here; check that nothing differs from it | minutes |
| d | **The run: needs Tuệ's yes** | about 2 hours on this laptop |
| e | Score once, write up by edge type | minutes |

The time: the saved results record 3.6 hours of work over all modules. With three sheets at a time that is 1.2 hours at best; say 2. No downloads, no cost, about 3 GB of memory. It can be stopped and resumed. If a module stops on a fault, the repair is a new commit and a new run with a new name.

## Step a, done 20 Dec
Blind clicks put 6 of the 7 corners right in the reference (`blind-clicks-reference.md`); Pak-Hin-Boun (E) stays and counts against the run. On seen sheets the module runs now agree on **465 of 466 (99.8%)** within 100 m, against 99% needed.

## Step b, done 20 Dec (before the run)
- **Qui Nhon (E)** is no longer placed by its name (`named_sheets: false` in `types.json`; old replays keep the old way). The ordinary rule for long sheets now places it, 14 m at most from the typed frame. No other sheet changed: 306 of 348 as before. A search of all the code the modules load found no other sheet handled by name that is still switched on.
- **Scan scale** moved to `work/placement/inputs/scan-scale-561.json`; the hand list is no longer opened.
- **Rough corners** predicted again (`scripts/placement/rough_corners.py`, 3.6 minutes, no network): 566 of 566 sheets, largest difference 0.003 px. In the run this step comes first.
- **Trial in an empty folder:** 12 sheets drawn at random (5 single, 5 double, 2 odd), every module that works sheet by sheet: 114 of 114 results the same as the saved ones. The steps that need the whole series (`scale`, `place`, `tick_labels`, `check`, `neighbours`, `decide`) were run on all 348 saved sheets.
- The 428 run still replays exactly; module tests pass.

## Steps c and d, 20 Dec
Tuệ's yes given 20 Dec ("lets just try running now"). Run `modules-2026-12-20-a`, started by `scripts/placement/clean_run.sh` at the commit that adds this line (its id is in the run's `commit.txt`), four workers. Marks as above, not moved.
