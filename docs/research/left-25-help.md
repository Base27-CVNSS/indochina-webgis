# Help on the 25 sheets left (rule, 21 Dec 2026, before any draw)

The groups are in `left-25.md`. Two short sittings: first Tuệ types the printed km at the corners, then Tuệ looks at the sheet beside the map where it would lie. Everything placed this way is **placed with help**, counted apart from the 517 and the 24.

## What each group gets
| Group | Sheets | Sitting 1: numbers | Then | Sitting 2: look |
|---|---|---|---|---|
| A | Phu-Diên (W), Cao-Bang (W), Cao-Bang (E), Tourane (E), Kralanh (W) | no | the run's nearest claim | yes |
| B | Quang Ngai, Kompong Thom (W), Vang-Vieng (W) (1st), Vang Vieng (W) (2nd) | all four corners | each corner placed by its own printed km (below) | yes |
| B | Tourane (W) (0.6% uneven, every other witness agrees) | no | the run's nearest claim | yes |
| C | Tchépone (W), Hanoi (W), Haut-Donnaï (one corner missing) | the three corners there | the three corners, each by its own km | yes |
| C | Vientiane Ban Keun, Ron (W) (1st) (two corners missing) | no | **stays with a person**: two corners cannot place a sheet with any check | no |
| D | Thakhek, Phan-Rang (E), Stung-Treng (W), Phan-Thiet (E), Ban Sot (E) | all four corners | the typed numbers take the place of the reader's; the judge runs again on that sheet. Placed: done. Not placed, but a nearest claim: to the look | if not placed |
| E | Siem Réap (E) (the diagram objects), Phu Diên Châu (W) (the printed grades object) | no | the run's claim. These witnesses speak to the cell, which a look settles | yes |
| E | Bac-Kan (W), Than-Poun (W), Luân Châu | no | **stay with a person.** The ticks object: they say the map may be shifted inside its frame, by metres, not by a cell. A look cannot overrule that. Reported as possible shifted content | no |

## Sitting 1: numbers
Each window is one corner's margin, shown whole; the corner's name only. Two boxes: the km number **written upright**, and the one **written sideways**, as printed; either may be empty. Six ordinary windows are mixed in: corners of placed 1st-list double sheets where the reader read both numbers and the run's frame names them (seed 20261230).
- **The sitting counts** if at least 5 of the 6 ordinary windows have both numbers right (within 0.05 km). Otherwise nothing typed is used.
- **Each corner by its own km** (groups B, C): the typed numbers give the corner's two km values. Which is east and which north, and their signs, come from the sheet's claim that the run names nearest (the one the look is asked about). The sheet is placed by the affine fit through its corners.
  - With 4 corners, the fit must leave every corner within **100 m** of its own km; otherwise it stays with a person.
  - With 3 corners the fit is exact and has no check of its own: only the look checks it. Reported as weaker.

## Sitting 2: look
The two-map page of `look-12.md` (`look_pair.py`): the sheet on the left drawn where it would lie, on the right the placed 2nd-list sheets there, or today's relief and rivers. Same ground, different, or can't tell. Eight traps (placed sheets drawn one cell off), as before.
- **The sitting counts** if no trap is called *same*. One trap called *same*: ask again with new traps. Two or more: the looks are not used.
- **Same:** placed with help. **Different** or **can't tell:** stays with a person.

## What it cannot show
A look says the cell; it does not measure metres. The B and C sheets rest on Tuệ's typed numbers and the look, with only the 4-corner fit as a check in metres. One person; the A and E sheets were picked by the program's own doubts.

Scripts: `scripts/placement/left_numbers.py` (sitting 1 and the placing), `scripts/placement/left_look.py` (sitting 2).

## Result (21 Dec, answers committed before each score, scored once)
**Sitting 1, numbers: counts** (6 of 6 ordinary windows right). 102 values asked on 45 windows: Tuệ and the reader agree on 43, both empty on 40, Tuệ only on 14, differ on 5 (Tuệ right on 3: Phan-Rang (E) SE 654.5 against 54.5, Phan-Thiet (E) SE 708 against 70, Vang-Vieng (W) SW 375 against 575, where the reader's raw text was `375K` and a later step changed it; the reader right on 2: Vang Vieng (W) NE and SE 362.5, typed 362).
- **D:** Phan-Rang (E) is placed by the judge on the typed numbers (catalogue, title, km, shape agree). It rests on one value read once (654.5), so it waits for a second read (Tuệ, 21 Dec: "may need second reader"). Phan-Thiet (E), Stung-Treng (W): shape objects (their corners are wrong where the scan windows are bad). Thakhek: the numbers make a 37.5 km frame, the corners found span about 52 km (the map runs past its frame). Ban Sot (E): its corners are wrong (bottom edge 185 px). All four stay.
- **B and C: fail as written.** Most of their corners print no km: only Vang Vieng (W) has three typed corners (and 362 for 362.5); Haut-Donnaï has three but no claim to give the signs; the rest have one or two. The run's corners on B are also the map picture's, not the frame's. All stay.

**Sitting 2, look: counts** (all 8 traps called different).

| Sheet | Group | Look | Outcome |
|---|---|---|---|
| Phu-Diên (W) | A | same | placed with help |
| Tourane (W) | B (0.6% uneven) | same | placed with help |
| Phu Diên Châu (W) | E (grades object) | same | placed with help |
| Siem Réap (E) | E (diagram objects) | same | placed with help |
| Cao-Bang (W) | A | different | stays; its claim (35.5 km wide) is wrong |
| Cao-Bang (E) | A | different | stays; as above (35.4 km) |
| Tourane (E) | A | can't tell | stays |
| Kralanh (W) | A | can't tell | stays |

**Count: 517 without a person, 28 with help (24 + 4), Phan-Rang (E) waiting for a second read, 20 left.**

## Second read (rule, 21 Dec, before it)
Tuệ: "use a fresh agent for the second read". The 19 values where Tuệ and the reader do not both give the same number lie on 12 windows. A fresh agent, told nothing of either answer, reads those 12 and the 6 ordinary windows of sitting 1, shuffled under new names: the two km numbers, upright and sideways, or none.
- **The agent's read counts** if it gets both numbers right on at least 5 of the 6 ordinary windows.
- **A value is taken** when two of the three reads (Tuệ, the reader, the agent) agree within 0.05 km. Otherwise it is left out.
- Then group D is placed again on the values taken. Phan-Rang (E) counts as placed with help only if its placement still stands.

## Second read: result (21 Dec, the agent's answers committed before the score)
**The agent's read counts:** 6 of 6 ordinary windows right. Two of three reads agree on 16 of the 19 values; 3 are left out (Ban Sot (E): NE sideways, NW both; the agent read none there).
- Taken against Tuệ: Vang Vieng (W) NE and SE sideways 362.5 (reader and agent; Tuệ typed 362).
- Taken against the reader: Phan-Rang (E) SE 654.5 (reader 54.5), Phan-Thiet (E) SE 708 (reader 70), Vang-Vieng (W) SW 375 (reader 575).
- **Phan-Rang (E): its numbers are unchanged, so its placement stands: placed with help.** Against the reference it is 4,514 m off, the same as Phan-Rang (W) before: the reference took the catalogue's 50 km where the print says 654.5, now read alike by two independent reads on this sheet.
- Group D's other sheets: only Ban Sot (E) loses values; it stays with a person either way (its corners are wrong). Groups B and C stay as before.

**Count: 517 without a person, 29 with help (24 + 5), 20 left.**
