# Blind clicks on Bac-Ninh (W) (rule, 20 Dec 2026, before the draw)

**Why.** One sheet, 101 m against 100, fails the double-edge method on the 120 (`double-print-120.md`, score 2). The new corners and the reference's are 3 to 4 px apart at three corners and 13 px at SE. The km box, a separate check, gives SE 2 px from the reference and 15 px from the new corner.

**Windows: 12.** The sheet's 4 corners, and 8 ordinary ones from 8 other sheets of the 120, drawn at random (seed 20261225) where the new corner and the km box agree within 3 px. 480 px of the scan, moved up to 80 px, shuffled. The page shows the corner's name only.

**Reading, fixed now.** 5 px, not 12: the two answers are only 13 px apart, and the last sitting's ordinary clicks were all within 3 px.
- The sitting counts if at least 7 of the 8 ordinary clicks are within 5 px of the agreed corner.
- **Click at SE within 5 px of the new corner:** the reference is put right there. "Right" is then met, all three marks are met, and the method replaces the catalogue route on the 120.
- **Anything else:** "Right" stays not met and the method is not adopted.

**Weak point.** Tuệ knows which sheet is in question, though not which windows are its. One corner, one person.

Script: `scripts/placement/bac_ninh_clicks.py`.

## Result (20 Dec, clicks committed before the score, scored once)
The sitting counts: 8 of 8 ordinary clicks within 5 px (largest 1.7). **At SE the click is 2.2 px from the reference and 15.5 px from the new corner: the new corner is wrong.** At the sheet's other three corners the click is about 1 px from the new corner. The km box had SE right (within 2 px of the click) and stops this sheet today.
**The method is not adopted; 488 stands.**
