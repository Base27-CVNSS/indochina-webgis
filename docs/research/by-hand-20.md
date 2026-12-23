# The 20 sheets left, placed by hand (rule, 21 Dec 2026, before the draw)

Tuệ, 21 Dec: "lets do the left with a person". The 20 sheets of `left-25-help.md` that no step could place: 12 with wrong or missing corners, 3 where the ticks object, 4 whose claim failed the look or got no answer, 1 with two corners missing.

**Method: matching points.** It needs no corner and no printed number. The page shows the whole sheet on the left (the saved half-size scan), and on the right the ground where it should lie, on the survey's km grid at 25 px per km. The right side holds every placed sheet that reaches there (both lists, the sheet itself left out), and under them today's relief and rivers, drawn in the survey's own projection. Where it should lie: the catalogue's cell; with none, the run's claim; with none, the places of its title's name. The right side covers that cell and 25 km around it, so a sheet one cell off is still there.

Tuệ clicks a point on the sheet, then the same point on the right: a village, a river mouth, a crossroads, a peak. At least 6 pairs, spread over the sheet. A point on an old placed sheet is better than one on today's relief.

**Two controls** are mixed in: placed 1st-list double sheets, drawn at random (seed 20261233), shown the same way. Nothing on the page tells them apart.

**Reading, fixed now.** The sheet is fitted by an affine map from its pixels to km, through all the pairs. Each pair is then left out in turn and predicted from the others (leave-one-out).
- **The sitting counts** if both controls pass, and each control's hand placement lies within **150 m** of the run's placement, at the corners.
- **A sheet is placed by hand** if it has at least 6 pairs, its points span at least 40% of the scan's width and height, and the leave-one-out misses are at most **150 m** (median) and **400 m** (largest).
- Otherwise it stays with a person.
- For the three sheets where the ticks object (Bac-Kan (W), Than-Poun (W), Luân Châu), the distance from the hand placement to the run's claim is reported. It is a measure of how far their content is shifted, if it is.
- "Can't place" is allowed.

**What it cannot show.** One person, and a fit to placed sheets that carry their own errors (within about 100 m). The leave-one-out misses measure the clicks and the sheet's own distortion, not the reference's.

Script: `scripts/placement/by_hand.py`.
