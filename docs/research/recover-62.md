# Recovering the stopped sheets: rules (20 Dec 2026, written before they are run)

**Why.** The clean run placed 488 of 566; 78 went to a person. Looking at the corners of those still stopped showed cases of the source that the program did not know. Each rule below names something a reader can see on the sheet.

**Not blind.** The cases were found on these sheets. The counts say what the rules recover here, not how often they would be right on a new series. What is tested is harm: planted errors, and the 488.

| Rule | What is on the sheet | What the program does |
|---|---|---|
| **1. Outermost corner** | On an open side a degree line stands just inside the map's edge | The corner moves out to the second line when the inner one goes on into the margin (0.8 or more of px 20 to 60 inked) and the outer one is whole (0.8 or more over 150 px) |
| **2. Empty border** | A line outside the map's edge with nothing in between | Alarm S22 is off when the inner line ends at the corner (0.2 or less inked). Between 0.2 and 0.8 it stays |
| **3. Skewed frame** | Opposite sides equal, one diagonal longer: a leaning sheet | Sides keep the limit of 0.45%; diagonals get 1%. One wrong corner always changes a side, and the placing takes up a lean |
| **4. Numbers** | "600kms"; "654K,500"; a 600 read as 000 | All three forms of the unit; six digits ending in 500 are half a km; no number starts with 0 but 0 itself |
| **5. One number, two corners** | The same km stands at both ends of an edge | Only where the numbers settle nothing: both corners vote together, and the catalogue must agree |
| **6. The cell the print names** | The grades name another cell than the catalogue | The sheet is tried there. The tick check must pass there, on both axes, with every other check |
| **8. The neighbours** (Tuệ's idea, added while the first replay ran) | Roads, rivers and contours go on into the next sheet | Where only the tick check stops a sheet, its cell counts when the placed sheets around it back it (`neighbour-joins.md`, tested on sheets set aside) |
| **7. Printed km, double edge** | Both km numbers at each corner | Where only the tick check stops a sheet, the frame from the printed km places it, if it is the catalogue's. Tried on 20 Dec (`double-print-120.md`): 15 sheets. The way of using it was chosen after that score |

**Rule 6 made stricter before it was scored:** the print's cell also needs the neighbours (rule 8). On Phu Diên Châu (W) they back the catalogue, not the print, and the first-edition sheet of the place prints the catalogue's row: the grade on the sheet is a misprint. The ticks read the same wrong grade and cannot see it.

Measured before writing (no reference used): rule 1 and 2, on 382 open corners, the inner line goes on 0.98 to 1.00 at 7 and 0.02 to 0.05 at 5, with none between. Rule 3, 7 sheets have only the diagonals over 0.45%, at most 0.71%. Rule 6, the print names another cell on 8 sheets, all single, all stopped, none with a reference.

## Marks
- **No harm:** none of the 488 is stopped or moves.
- **Right:** every newly placed sheet with a reference is within 100 m. Known beforehand: Phat-Diêm (E) and Thanh-Hoa (W) will be over, as they were with a person's clicks, because the reference has its corner on the inner line. They are counted as over and reported, not excused.
- **Planted cells (rules 4, 5, 7):** the catalogue's cell moved to each of 8 neighbours: no sheet is placed over 1 km off.
- **Planted cells (rule 6):** the ticks read at each of 8 neighbours of the cell the print names: none passes.
- **Planted corners (rule 3):** one corner moved 60 px on every placed sheet: the new limits catch as many as the old ones.

A rule that misses its mark is taken out, not repaired. The clean run's 488 stays the first number; the new total comes after it, as "with the cases found afterwards", and needs one full run at the end.

## Result (21 Dec 2026): 523 of 566, by replay
Every changed step was replayed on all sheets from the clean run's saved results. This is not a full run. Full list: `recover-62-score.txt`.

| Mark | Result |
|---|---|
| No harm | **met**: none of the 488 stopped or moved |
| Planted corners (rule 3) | **met**: 8,368 of 8,368 caught, as before |
| Planted cells, ticks (rule 6) | **met**: 0 of 64 pass |
| Planted cells, km (rules 4, 7) | **met**: 0 of 2,296, after rule 5 was taken out |
| Right | **missed as written**: 17 of 20 with a reference within 100 m; 15 more have none |

**Two things changed after the first score.**
- **Rule 5 is out.** It took 10 of 2,296 planted cells. No sheet needed it.
- **The outer line's middle.** The first version took the far side of the line, about 3 px too far out. First score of "Right": 15 of 20.

**The three sheets over 100 m. In each the sheet speaks against the reference:**
- **Phat-Diêm (E), 214 m, and Thanh-Hoa (W), 132 m** (named beforehand). The grade line of 115.4, or 114.6, must stand 13 px inside the frame by the printed km. The inner line stands there on both, so it is the grade line and the outer one is the edge. The same sum holds on the other three sheets that rule 1 placed. The reference has its corner on the inner line.
- **Phan-Rang (W), 4,514 m.** The sheet prints 654K,500 at its south edge and is 54.4 km high in pixels. The reference took the catalogue's 50 km.

They stay counted as misses until the reference is put right under a rule of its own.

| New by | Sheets |
|---|---|
| The printed km, double edge (7) | 15 |
| Outermost corner (1) | 5 |
| Skewed frame (3) | 5 |
| Numbers and empty border (2, 4) | 5 |
| The neighbours (8) | 3 |
| The cell the print names, backed by the neighbours (6) | 2 |

**Limits.** The rules were found on these sheets. 15 of the 35 have no reference. Hanoi (W): rule 1 moves a corner where no grade line is due; the sheet is still stopped by its other alarms.

**To look at.** The neighbours back no cell for three placed sheets, with scores under 0.15 in their own: Huong Khé (W) 18cf8ecc, Muong May (W) 0576d9eb, Ha Tinh (E) af1c3c1f. No placed sheet fits clearly better elsewhere.

# Second pass (21 Dec 2026): rules, written before the replay
Seen first on pictures of the shared edges: roads, rivers and one temple (Beng Mealea, half on Banteai Srei (E), half on Siem Réap (E)) go on across the edge at the cell the print names. The cut-offs of rule 9 were set with these four sheets in view.

- **Neighbours, more of them.** A placed sheet counts when its frame has the standard size, whatever rule gave the frame. A stopped sheet whose cell the neighbours back counts as a neighbour for the others, and so on until no more are added.
- **9. Two claims, the neighbours choose.** Print and catalogue name different cells. The print's cell counts when it scores 0.35 or more, leads the catalogue's cell by 0.20 or more, and is the best around. One neighbour is enough, because the ticks must also pass there. On the odd half, a wrong claim beat the true cell by this rule in 2 of 3,866 tries.
- **Marks:** none of the 523 stops or moves; the test of `neighbour-joins.md` still meets its two marks with the wider choice of neighbours; no planted cell passes the ticks (rule 6, as before).

## Result of the second pass (21 Dec 2026): 529 of 566, by replay
- **No harm: met.** None of the 523 stopped or moved. **Planted errors: all caught** (0 of 64 cells by the ticks, 0 of 2,296 by the km, 8,464 of 8,464 moved corners).
- **The neighbour test with more neighbours:** 85 of 135 right cells pass (63%), 1 of 7,540 wrong ones. Both marks still met. This half was scored before, so it is a check, not a new test.
- **New:** Kralanh (E), Banteai Srei (W), Banteai Srei (E), Ban Khana (W) (rule 9), Tang Phloch (E) (more neighbours, 0 m from the reference), Ya Li (E).
- **Ya Li (E) came after the first replay (528), by putting right a fault:** the trial at the print's cell left out the step that takes the frame from the sheet's shape, and made it 1.2 km too wide.
- **Right:** 18 of 21 with a reference within 100 m; the same three over. 20 of the 41 new sheets have no reference.
- **Phu Diên Châu (W)** stays with a person: the neighbours lean to the catalogue (0.46 against 0.05), the print names a row two cells south, and the ticks fail at the print's cell.

**The three placed sheets that match no neighbour** (Huong Khé (W), Muong May (W), Ha Tinh (E)): looked at by Claude on pictures of the edges. Roads, rivers or valleys go on across the edge on the first and last. On Muong May (W) there is little to compare, but nothing speaks against it. The two sides are drawn in different styles, which is why they score low. All three agree with the ticks and the printed cell.
