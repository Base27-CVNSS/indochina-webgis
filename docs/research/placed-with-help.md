# Placed with help: corner clicks on the sheets the run stopped at a corner (rule, 20 Dec 2026, before the draw)

**Question.** The clean run `modules-2026-12-20-a` placed 488 of 566 sheets and left 78 to a person. How many more can be placed when a person gives only corners, and
what does that cost? The program then runs the same steps and the same checks on the clicked corners (`work/placement/CONTRACT.md`).

**Sheets: 42.** All sheets whose first task is a corner: 29 with named corners in doubt, 13 that need all four. 93 corners.
**Windows: 105.** Those 93, and 12 ordinary corners, one each from 12 sheets the run placed (seed 20261226). 480 px of the scan, moved up to 60 px, shuffled.
The page shows the corner's name and nothing else. `u` = cannot find it.

**Reading, fixed now.**
- **The sitting counts** if at least 10 of the 12 ordinary clicks are within 5 px of the program's corner.
- **Useful:** at least 14 of the 42 are placed. Fewer than 7: the corner task is dropped from the method.
- **Right:** of those placed that the reference run also placed (at most 21 can be compared), none is further than 100 m from it. One: open, until looked at. Two or more: fail.
- **Wrong clicks caught:** on every sheet placed with help, one clicked corner is moved 60 px (about 500 m) in a random direction, and all is run again. At least 9 in 10 must
  be stopped. The same with 25 px (about 200 m) is reported, with no mark.
- **Cost:** seconds per window and per sheet placed, from the page's clock; pauses over 60 s count as 60.

They are counted as *placed with help*, never in the 488.

**Weak points.** One person, who has seen some of these sheets before. The reference was itself partly made with hand clicks, so it is not a second
witness of the corner, only of the place. A sheet with no reference is reported as unchecked. No cut-off changes after this.

**Trial of the machinery, before the rule, on 12 placed sheets:** with the program's own corner given back as a click, 12 of 12 sheets came out the same; moved 60 px, 12 of 12 were stopped.

The distance measure was checked on the run itself before the rule: 463 of 464 within 100 m, the one known miss (114 m).

Script: `scripts/placement/help_corners.py` (`draw`, `page`, `take`, `plant`, `score`).

## Result (20 Dec 2026, clicks committed before the score, scored once)
| Mark | Result | |
|---|---|---|
| The sitting counts | 12 of 12 ordinary clicks within 5 px (largest 2.6) | yes |
| Useful | **16 of 42 placed with help** (double 13 of 32, single 3 of 6, odd 0 of 4) | met |
| Right | 12 compared, **two over 100 m** (Phat-Diêm (E) 213 m, Thanh-Hoa (W) 134 m) | **FAIL as written** |
| Wrong clicks caught | 16 of 16 moved 60 px were stopped; 13 of 16 moved 25 px | met |
| Cost | 2.3 s a window, 212 s in all, 13 s for each sheet placed; 8 corners "cannot find" | |

**Why two are over (looked at after the score, so a reading, not a pass).** On the open side these sheets have two lines about 14 px apart: the edge of the map, and a degree line
just inside it (`double-print-build.md`, S22). The page asked for the place "where the map picture ends", and the clicks stand on the outer line. On both sheets the reference has a corner on the
inner line. The frame's own shape, which uses no reference, sides with the clicks:

| Sheet | Open side out of parallel with the closed side, px: click | reference |
|---|---|---|
| Phat-Diêm (E) | 1.2 | 17.2 |
| Thanh-Hoa (W) | -0.5 | one corner missing; the program, which had the same corner at NE, -15.5 |
| Phu-Nho-Quan (W), 96 m | 1.2 | 16.0 |
| Nam-Dinh (E), 89 m | 0.0 | 14.2 |
| Son-Tây (E), 88 m | 0.0 | -13.7 |

On 155 sheets with an open side that the program placed by itself it is 0.2 in the middle, and 9 in 10 lie between -4.3 and 7.0. So the reference most likely has one corner of each of
these sheets on the degree line. Not so clear: Bac-Ninh (W), 71 m, where the click leaves 14 px. The reference is not changed here: that needs its own rule.

**The 26 not placed:** on 14 the sides still differ (S10), though on most a person has now seen all the corners in doubt: the paper or the scan is uneven, or
the sheet is not a rectangle. The others need ticks or km numbers as well, or have no method (odd).

**What it means.** 16 sheets are *placed with help*, apart from the 488. Their place is checked for 10 within 100 m, disputed for 2, unchecked for 4.

## The outermost corner (a lead, 20 Dec 2026, found after the score)
Tuệ saw the pattern: on these sheets the right corner is the outermost one. Looked at on all 382 corners on the open side of double sheets (191 sheets):
- **"Always the outermost" is wrong on two sheets.** At 9 corners a second vertical line stands 13 px or more further out. At 6 the click is on it (1 to 4 px); at 3, on the two
  Battambang sheets, the click is on the inner line (1 to 3 px), and the outer one only closes an empty border.
- **What tells them apart:** where the outer line is right, the inner one is a degree line, and it goes on out into the margin (0.98 to 1.00 of the next 40 px inked, against 0.02).
- **Rule:** move the corner to the outer line when there is one 13 px or more further out and the inner line goes on into the margin.
- **What it would do:** it moves one corner on 6 sheets, none of them among the 488. With no click, 5 of the 6 are placed, on the same frame as with the click. Hanoi (W) still has a declined corner.

Not adopted, and not counted: the rule was found on the sheets it is tried on, and no other sheet of the series shows the pattern, so there is nothing left here to test it on
blind. Script: `scripts/placement/outer_corner.py`.
