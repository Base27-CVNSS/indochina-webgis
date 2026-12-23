# Blind clicks on the reference's doubtful corners (rule, 20 Dec 2026, before the draw)

**Why.** The clean run must agree with the reference run on 99% of sheets. On 6 double sheets the new corners and the reference's differ at 7 corners by 14 to 50 px. One of the two is wrong. Claude's look says the reference, but Claude knew which was which.

**Windows: 24.** The 7 doubtful corners, and 17 ordinary ones: one corner each from 17 other double sheets, drawn at random (seed 20261224) where both answers agree within 3 px. 480 px of the scan at full size, the centre up to 80 px off the midpoint of the two answers, shuffled. The page shows the corner's name only: no sheet, no answer, no sign of which windows are doubtful.

**The click.** The corner of the map's own frame, where the map picture ends; "can't find" is allowed.

**Reading, fixed now.**
- The sitting counts if at least 15 of the 17 ordinary clicks lie within 12 px of the agreed corner.
- A doubtful corner is **put right in the reference** if the click lies within 12 px of the new corner and more than 12 px from the old one.
- Otherwise the reference stays as it is, and the sheet counts against the run.
- The reference changes in a new file, with the list of changes; the old one is kept. The 99% mark does not move.

**Weak point.** Tuệ knows that doubtful corners are in the set, not which. 7 corners, one person.

Script: `scripts/placement/reference_clicks.py`.

## Result (20 Dec, clicks committed before the score, scored once)
The sitting counts: 17 of 17 ordinary clicks within 12 px of the agreed corner (none over 3 px). **6 of 7 doubtful corners are put right**; on the seventh the reference stands.

| Corner | Click to new, px | Click to old, px | |
|---|---|---|---|
| Mu-Gia (E) NE | 0.7 | 50.0 | put right |
| Pho Bình Gia (W) SE | 1.0 | 29.1 | put right |
| Pak-Hin-Boun (W) SW | 0.7 | 24.0 | put right |
| Pak-Hin-Boun (W) NE | 2.5 | 15.3 | put right |
| Hon-Gio NW | 1.0 | 23.0 | put right |
| Borikhane (E) NE | 0.7 | 21.3 | put right |
| **Pak-Hin-Boun (E) NW** | **17.2** | **1.1** | **reference stands; the new corner is wrong** |

The corrected corners are the places clicked, not our finder's answers: `work/placement/inputs/reference-corner-fixes.json`. Only scoring reads it. `score/own_print.py --old-reference` gives the numbers before.
**Not looked for:** reference corners that are wrong in the same way as ours would show no difference, and were not in the set.
