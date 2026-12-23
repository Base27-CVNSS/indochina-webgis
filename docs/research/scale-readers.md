# Does the scale help the readers and the claims? (21 Dec 2026, measured before building)

Tuệ: "does the resolution help refining readers"; then "both" (scale checks on the readers, and frame size from the corners and the scale in the claims). Measured first, on run c's readings and corners; nothing built yet. Script: `work/placement/score/scale_reads.py`, output `runs/modules-2026-12-21-c/scale-reads.txt`.

## Readers (km numbers)
Rule of the check: two readings on opposite edges must differ by the frame's size in pixels × 8.47 m (within 4%, so that the scans 2–4% finer pass); two on one edge must be equal. A reading in a pair that fails and in no pair that holds is flagged. (A tolerance of 1% flagged right readings on the finer scans: 46 flags; 4% is what the scan groups allow.)
- **Placed sheets (295 with readings, 1,641 readings): 26 flagged; 17 are real misreads** (against the placed frame: 755 for 75, 850 for 650, 929, 682, 585…). Of the 9 right ones, 7 are the partner in a disagreeing pair (the scale says one of the two is wrong, not which) and **2 are lone false flags (0.1% of readings)**.
- **Stopped sheets (37 with readings, 185 readings): 15 flagged**, e.g. Phan-Rang (E) 600 against 54.5 (the scale asks for 654.6; Tuệ and the agent read 654.5), Tourane (E) 300 against 500 on one edge.
- **What it changes: no decision.** The run already leaves one misread out per sheet, and the scale cannot pick within a pair on its own. It does predict the right value where one reading of a pair is good (Phan-Rang (E): 654.6 asked, 654.5 printed), so it could replace a second human read for that kind of slip. Not built: no sheet would move.

## Claims (frame size from the corners and the scale)
The run makes an unprinted edge from the other axis and the frame's shape (`own_print.frames`). Of the six sheets where the scale says the frame is not one cell, none fails on that:
- **Haut-Donnaï** (75 × 50 km, print 150–225 by two reads): the corner finder declined SE, but its own candidate gives sides equal within 8 px and 8.49 / 8.46 m per pixel across and down: right in size and shape. **Luân Châu** (75 km wide): SW declined, and its candidate is 153 px off: wrong.
- **Cao-Bang (W), (E):** print 600–650 (50 km), pixels 52.9 km: print and frame disagree; the scale now objects, as Tuệ's look did. Needs an eye on where the 650 line meets the frame.
- **Quang Ngai** (50.6 km wide, scale 8.46 both ways): top and bottom differ by 1.3%, so `shape` objects.
- **Thakhek:** the print says 37.5 × 50 km, the corners span 54 × 51: the corners are the map's (it runs past the frame), not the frame's.
So frame size from the scale frees none of them.

## The one lead
**A declined corner accepted when the four corners then pass `shape` and `scale`.** It would place Haut-Donnaï with the typed numbers (help), and maybe other single-declined corners. Worry: `shape` allows 0.45% between sides (about 25 px, 210 m), above the 100 m line, so the test needs a tighter side check and a hide-one test on placed sheets with planted corner shifts. Not started.
