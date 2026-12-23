# The double sheets not yet built: one-page look (20 Dec 2026)

213 double sheets have no corners, read, check or decide module yet. 43 were set aside at random first (`work/placement/inputs/double-set-aside.json`): not opened here, scored once at the end.
Everything below is the other 170, from saved pictures. Scripts and reads: `work/placement/looks/double-not-built/`.

**Question.** What do these sheets print, and what could place them? **Answer.** The km boxes state the position, but in another number order than the double sheets already built.
**So what.** Reuse the network finder and the km box; add one label (number order) and one reading rule. The catalogue becomes a claim to check, no longer the source.

## 1. What fails is the closed frame, not the open side (all 213, run `2026-12-18-clean-c`, outcome counts only)
| Frame | Sheets | Placed | Main reasons |
|---|---|---|---|
| Open on a side | 189 | 158 (84%) | no confirmed cell 17, opposite sides differ 10 |
| Closed | 21 | 3 (14%) | no confirmed cell 18 |
| Broken | 3 | 1 | |

On closed sheets the corners are plain to see. They fail because the catalogue has no usable cell, or the print names another one, and the old route needs the two to agree.

## 2. The numbers are the other way round
![Corner boxes](figures/double-number-order.png)

| | Double sheets built | These sheets (nearly all) |
|---|---|---|
| Level number | north or south edge | **east or west edge** |
| Turned number | west or east edge | **north or south edge** |
| Counted from | a false origin, so never negative | the survey's own axes, **no sign printed** |
| Forms | 700K, 737K5 | 0K, 41K, 37K500, 112K5 |

At least 3 of the 170 (Borikhane (W) and (E), `b16b2c17`) use the built sheets' order, so the order must be read from the sheet, not from the edition.

**The missing sign.** The order of two values gives it: west 41, east 0 means west of the axis; north 50, south 0 means above it. A closed sheet therefore gives size, position and sign by itself.
A sheet open on one side prints two boxes: north, south and one side. North and south get their sign from their order; east or west of the axis needs a degree label or the catalogue, and the width must come from the shape.

## 3. How well today's readers do (rough corners, nothing tuned on these sheets except the number forms and the order)
| | Read | Right |
|---|---|---|
| Km box reader (wide window) | 262 numbers | 258 (98.5%) |
| Tight crop at the corner | 256 numbers | 238 (93%); 7 of the 18 misses are Borikhane's other order |

Right = equal to the frame of the reference run, which for some sheets a person typed from the same print. The order was found on these sheets, so this is not a test.
**The weak point is coverage, not mistakes:** 344 of 584 numbers read on sheets open on one side (59%), 69 of 152 on closed ones (45%). Better corners should help the tight crop, which was cut at the rough ones.
Misses are mostly a lost digit (250 for 750, 4 for 41), which the opposite box or the frame's size would catch.

**Within reach now:** 41 of the 170 were not placed. On 21 of them the numbers already read give top, bottom and at least one side (closed 11, open 9, broken 1).

## 4. Proposed build, smallest first
1. **Corners:** the network finder and the km box check, as on the other double sheets.
2. **Number order** as a label from the print: which way round, which origin.
3. **Position from the print:** edges from the boxes, sign from their order, size confirmed by the shape. Then compare with the catalogue; a conflict goes to a person unless all boxes agree with each other.
4. **Open sheets:** the same with two boxes, plus a degree label for east or west.

**Stop rule.** Write the pass line first, build on the 170, score the 43 once. Stop building when the total is safely past 455; the rest go to a person.
