# Three checks against a misread number and a wrong corner (rule, 21 Dec 2026, before the tests)

Tuệ, 21 Dec: "fix these and add how we catch the error, and possibly build into the system".

## What went wrong
**Plaine des Jarres (E), 1st.** It prints 225 K at both east corners. The reader took NE for 225 and SE for 226 (two of three reads). One number of four or more may be misread, so the judge built a frame with each number left out: east edge 225, and east edge 226. Frames within 2 km counted as one claim, and the first built was kept: 226. Neither the reader nor the person's look was asked which. The sheet lay 1.0 km too far west.
**Pak-Hin-Boun (E), 1st.** Counted as an error of the run (114 m). On the scan the run's NW corner is on the corner of the frame; the reference and the blind click are on the line 17 px inside it, which is the 20-grade parallel. Seen with the answer known, so not blind.

## The checks
1. **Two readings stay two claims.** Two frames from the printed km that differ by more than 0.5 km are no longer merged. Then another witness must choose, or a person.
2. **`cell_lines`, a witness of the frame.** On an axis where the claimed frame has the size of a cell (within 0.3 km), its edges must lie within 0.3 km of the cell lines (multiples of 37.5 km east, 50 km north). Otherwise it objects. It never says yes. It cannot see a shift of a whole cell, nor judge a sheet of another size.
3. **`line_check`, a step after the run.** The sheets print meridians and parallels every 0.2 grade across the map. From the placement, each such line has a place in the scan. Look 1.4 km to each side of it and measure how far off the printed line is. A line counts when it is seen on at least half of its length and no other offset is nearly as good. *Agrees*: lines seen in both directions, all within 150 m. *Objects*: a line seen, over 150 m off. *Cannot tell*: anything else. It moves nothing: an objection sends the sheet to a person.

150 m is the limit already used for the degree lines (`degree-lines-12.md`); their own test was off by up to 137 m. So check 3 cannot see an error like the 114 m of Pak-Hin-Boun.

## Tests, marks fixed now
**A (checks 1 and 2), planted misreads.** On every double sheet placed in run f with four or more numbers read, each number in turn is made 1 too high and 1 too low, and the decision made again from the saved answers, with the old rule and the new. *Wrong* = placed over 0.5 km from the run's frame. Marks: no wrong placement with the new rule; and on the sheets as read, no decision or position of the 523 changes. The checks were built after seeing one such error, so only the planted errors are a test.
**B (check 3).** Sheets split by their id into two halves. The step's constants are settled on the first half; the second half is scored once. Plaine des Jarres (E), Pak-Hin-Boun (E), the 12 placed by these same lines, and the 10 sheets of the earlier controls are left out of the score. Marks on the second half: (1) with the placement moved 1 km east, west, north or south, *agrees* 0 times, and *objects* on at least 95% of the sheets on which the unmoved placement agrees; (2) *objects* on at most 1% of the sheets as placed, after every objection is looked at on the scan and true errors are set apart. Reported beside them: on how many sheets it can tell, by edge type.

If A passes, checks 1 and 2 become the default. If B passes, the step joins both run scripts. If either fails, it stays out and is reported.

## Test A, result (21 Dec): NOT met as written
As read, no decision or position changed. Planted ±1 km, first list (178 sheets, 1,552 plants): the old rule placed 310 wrong, the new one **10**; the mark was 0. Second list (111 sheets, 1,724 plants): none wrong with either rule, but the new one sends 121 to a person against 2. In 9 of the 10 a number that nothing repeats is wrong, so the frame is 49 or 51 km high, no longer the size of a cell, and `cell_lines` keeps silent.

## Revision (written before its test)
**What the series shows (all 566 frames of run f):** apart from Plaine des Jarres (E), every edge lies within 0.1 km of a cell line, or at least 3.0 km from one (the 20 or so sheets drawn past their cell).
**So `cell_lines` now objects to any edge between 0.3 and 2.5 km from a cell line, whatever the sheet's size.** The gap was read off the same sheets, so "no false alarm here" is no evidence for another series.
**Test A2, a kind of error not used so far:** on the same sheets each digit of each number read is replaced by the digits it can be taken for (0-6, 0-8, 1-7, 2-7, 3-8, 5-6, 3-5, 6-8, 8-9, 4-9, 0-9, both ways), one digit at a time. Marks: (1) as read, nothing changes; (2) at most 1% of the plants placed wrong. The ±1 plants are scored again beside it (seen, not a test).
If both are met, checks 1 and 2 become the default, and A stays on record as failed.

## Test A2, result: met
| Planted | Rule | Right | To a person | Wrong |
|---|---|---|---|---|
| 1 km (seen before the revision) | old | 2,242 | 724 | **310** |
| | new | 3,135 | 140 | **1** |
| a digit taken for another | old | 10,774 | 599 | 1 |
| | new | 10,910 | 463 | 1 |

289 double sheets, 523 placed sheets as read: none changes. The digit test hardly tells old from new; the gain is on errors of 1 km. The one left is Phan-Thiet (E), a sheet drawn 8 km past its cell, 708 read as 709: nothing else on it repeats the number. **Checks 1 and 2 are the default.**

## Test B, first half (settling)
Double: 130 of 135 agree, 5 cannot tell, 0 object; moved 1 km, 526 of 528 objected to, never agreed with. Single: 98 of 103 cannot tell and 4 false alarms: **single sheets do not print the lines across the map, so the step does not ask them.** That is the only change; the constants stay as first written. The second half, double and odd only, is scored once from here.

## Test B, second half (scored once, 21 Dec): met
141 sheets, 8 with no scan saved whole. As placed: 127 of 133 agree, 6 cannot tell, **0 object** (mark: at most 1%). Moved 1 km: of 508 tries on the 127, **504 objected to (99.2%; mark 95%), 4 cannot tell, 0 agreed with**. The step joins both run scripts; a sheet it objects to goes to a person (`score/table.py`).

## In the run (21 Dec, `modules-2026-12-21-g`, decision steps on top of the full run)
**524 of 566 with no person** (run f: 523), 42 with help. Plaine des Jarres (E) is placed with its printed 225, 12 m from the reference, by itself: the misread value had made the catalogue object. No other placed position changed. The line check agrees on 277 of 302 placed double and odd sheets, cannot tell on 25, objects to none; on run f's position of Plaine des Jarres (E) it objects (996 m).
**One false alarm, repaired after it was seen:** Muong Phine (W), one of the 10 control sheets left out of the score. Its west edge is the 115-grade meridian, hidden behind the frame, and the red kilometre line 1 km away was taken for it. A line on the frame's own edge is no longer asked. Both halves scored again: the second unchanged (127, 6, 0; 504 of 508), the first 131 agree, 522 of 524.
**Not covered:** single-edge sheets (no km at the corners, no lines across the map); a number read once on a sheet drawn past its cell; a wrong corner of under 150 m.

**Pak-Hin-Boun (E):** the run's corner stands. By the lines it lies 38 m from its printed value, the reference's 109 m. The reference file is not changed, because we knew the answer when we looked: the count stays 485 of 486.
