# Does bending the drawing to today's rivers bring it closer to the ground? (rule, 15 December 2026, written before the draw)

**Why.** `river-bend.md` passed on clicks that had given the idea. This asks the same on sheets never clicked.
**The bend, frozen:** the field of `river_bend.py` from `river-check/bend/offsets.json` (hash kept in the draw). No click enters it.

## Sample: all there are
Public 2nd-edition sheets with no ground click of any kind. Each frame is cut into 3 x 3 boxes; a box counts if the bend
moves at least 60% of it by 300 m or more. Every sheet with 2 such boxes or more is taken. Up to 3 boxes a sheet, drawn at
random, one click in each; a fourth is the spare. Seed "bend". The test speaks only about ground the bend moves.

## The sitting
The page of the earlier tests, on the live placement: old sheet left, today right, today moved 0.8-2.0 km at random. No
names; the page does not show where the bend would put anything. One new line on the page: keep off rivers and streams where
possible, because the bend was fitted to rivers. A second look after every 5 finished sheets, up to 3; more than 1 over
500 m voids the sitting. Scored once, when Tuệ says it is over.

## Marks, on the clicks in moved ground (bend of 300 m or more at the click)
Sheet error = median of its clicks, now and bent. One click is enough for a sheet.
- **A.** The median sheet error falls by at least a third.
- **B.** The bend brings at least 70% of the sheets closer.
- **C.** At most 20% of the sheets get worse by more than 100 m.
- **D.** On the clicks over 300 m from any river or stream of today's map the median error falls by at least a quarter. With
  fewer than 8 such clicks D is not judged, and the paper says the result is shown at rivers only.

All that are judged are needed. Fewer than 10 sheets scored: no verdict. On the old clicks in moved ground (26 sheets) the
bend gave 1,159 -> 269 m, 85% closer, 15% worse by over 100 m; on the 8 random ones 887 -> 589 m, 75%, 25%. So the marks can fail.

## What follows
Pass: the paper reports it as a test, and a public change is put to Tuệ as a separate question. Fail: no sheet is bent.

**Limits.** One reader, who knows that every box shown is one the bend moves, but not by how much or which way. If the live
placement is several km off, the reader may pick a nearer wrong match; that works against the bend.

## Amendment (15 December 2026, after the first draw, before any picture was fetched or click made)
The draw gave 11 sheets, too close to the 10 a verdict needs. Sheets with **one** such box or more are now taken, drawn again with the
same seed. With fewer than 3 boxes a box is shown again and the reader picks a different spot in it. The marks do not change.
The second draw gave 24 sheets. Two clicks a sheet instead of up to three, to keep the sitting under an hour (48 clicks).
After 5 clicks, at Tuệ's ask and with nothing scored: the page opens on Google satellite with labels; Esri and the other views stay on the `s` key. Earlier tests opened on Esri.

## Result (15 December 2026, scored once; `blind-bend/score.json`): FAIL, marks C and D
46 clicks on 23 sheets (Chong Kal (W) could not be clicked), 42 in moved ground. Repeats 31, 49 and 37 m: the sitting stands.

| Mark | Needed | Got | |
|---|---|---|---|
| A. Median sheet error | falls by a third | 997 -> 539 m (46%) | pass |
| B. Sheets closer | 70% | 18 of 23 (78%) | pass |
| C. Sheets worse by over 100 m | at most 20% | 5 of 23 (22%) | **fail** |
| D. Clicks over 300 m from water (9) | falls by a quarter | 359 -> 1,518 m | **fail** |

Sheets over 600 m: 19 now, 11 bent. **No sheet is bent.**

Looked at after the score (development):
- **Four good sheets were broken:** Hoi Xuan (W) 118 -> 1,767 m, Bao-Lac (E) 248 -> 1,898, Muong Het (W) 132 -> 3,478, Ban Me Thuot (W)
  79 -> 1,062. On the first three the whole-sheet river check says the sheet is in place (45, 87, 108 m). The fifth, Kralanh (W), rests
  on one click 6.3 km off on a sheet that check puts at 129 m: perhaps a wrong match.
- 5 of the 9 clicks in D lie on the broken sheets, so D and C are largely one fault, not two.
- "Do not bend a sheet the whole-sheet check passes" would have spared three of the four, and also left out Borikhane (W) and Son Ha (W), which
  the bend helped. It was seen after the score and cannot be tested here: this test used every eligible unclicked sheet.
- **Warnings:** 15 of the 17 warned sheets are over 600 m on their moved ground (boxes chosen because the rivers disagree, so not a rate
  for all warned sheets). Borikhane (W) (1.1 km in one box), Son Ha (E) and Banteai Srei (W) are far off there with no warning; so is Kralanh (W)
  if its click is right.
