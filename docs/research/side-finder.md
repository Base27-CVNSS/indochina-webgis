# Unified side finder (development)

**Question.** Can one finder, the same for both editions, place the four frame corners by finding the long straight
lines along each whole side and taking the corners where the chosen lines cross (MapEdge's design, Meijers & Schoonman
2024)? It would replace both fine steps: the 2nd-edition line finder in a 600 px window and the 1st-edition corner U-Net.

**Why.** The window finders are fooled by things that are straight only near the corner: the km label row and short margin
lines (16 Dec look, `fresh-run.md`). Along a whole side those drop out.

## What it does (fixed before scoring)

Script: `scripts/indochine100k/side_finder.py`.

1. **Start:** the five-fold rough corners (`corner-finder/folds/rough-corners.json`); each sheet's guess comes from a model
   that never saw it.
2. **Pixels:** half-resolution tiles (scale factor 2), read from the local cache only. Every sheet is cached whole at that
   level except about 69, whose sides lack samples; those sides are declined, not fetched.
3. **Sample:** along each side, from 8% to 92% of its length, every 64 px: a dark profile 150 px either side of the rough
   line, averaged over 48 px. Dark peaks become points.
4. **Long lines:** straight lines (tilt within 0.02) carried by points at 60% or more of the sample positions. Everything
   else (labels, short lines, map detail) is dropped. Several long lines per side are normal: the frame, the lines of the
   border bands outside it, and km grid lines inside the map.
5. **Which line is the frame (the one learnt step).** A gradient-boosted classifier (scikit-learn defaults, no tuning)
   scores each long line from its own features and its neighbours: rank from inside, number of lines, distance to the
   innermost line, to the next line outward and inward, darkness just inside and just outside, ink, share of points,
   offset from the rough line, and the edition. Label: the line lies within 4 px of the current frame line at both ends of
   the side. **Trained and scored out of fold**, using the same five folds as the rough finder: a sheet's choice comes
   from a model that never saw it. The current corners are training labels and the yardstick, nothing else.
6. **Choose or decline:** take the highest-scoring line if its score is at least 0.5; otherwise decline the side.
7. **Corners:** where the chosen lines of adjacent sides cross. A corner with a declined side is declined; a sheet with any
   declined corner goes to a person.

## Test (fixed before scoring, scored once)

Yardstick: the current corners (2nd edition `corners-refined-all-561.json`; 1st edition `model-v2/corners-all.json`).
A sheet is **same** if all four corners are within 12 px, **differs** if all four are given and one is further,
**declined** otherwise. Compared with the window fine steps started from the same rough corners (version 2,
`fresh-run.md`: 2nd edition 298 same / 9 differ / 41 declined; 1st edition 197 same / 3 differ / 12 declined).

- **PASS (adopt for the fresh run):** for each edition, at least as many same sheets as version 2 **and** no more differ
  sheets than version 2 plus 2.
- **PASS for one edition only:** use it for that edition; the other keeps version 2.
- **FAIL:** keep version 2 (or the band rule if Tuệ picks it).

This is development: every sheet has been seen before. The test that counts is the fresh run.

## Result

**v1 (16 Dec, scored once): FAIL for both editions.**

| Edition | same | differs | declined | no current | version 2 (bar) |
|---|---|---|---|---|---|
| 2nd | 187 | 10 | 151 | 0 | 298 / 9 / 41 |
| 1st | 132 | 10 | 70 | 6 | 197 / 3 / 12 |

Why (counted per side, against the current corners): the frame line was not among the long lines often enough.
187 sides of the 2nd edition had too few samples because their half-resolution tiles were not cached; 103 sides had no
long line at all; the frame was 4–8 px from the nearest line on 167 sides (label tolerance 4 px too tight for corners
that scatter 2–3 px about the line at the ends). Looking at the misses: the v1 peak cut (40% of the way to the 99th
percentile) dropped thin frame lines next to the thick graduated bar or dark map detail.

**v2 (development, changes made after v1's score; same bar, scored once):**
- a half-res tile that is not cached is built from the full-res tiles under it when those are cached;
- a peak counts if it stands 8 grey levels above the lowest point within 6 px on both sides (local, not global);
- peak centre weighted above the local floor;
- training label tolerance 8 px (was 4).

Detection after v2 (frame within 8 px of a long line): 2nd edition 1,203 of 1,392 sides (111 still lack samples),
1st edition 794 of 842.

**v2 scored once (same bar): FAIL for both.** 2nd edition 234 same / 15 differ / 99 declined; 1st edition
166 / 10 / 35 (7 with no current corners).

**v3 (development): v2 plus the 1,516 half-res tiles the uncached sides needed** (fetched from the R2 tile host,
0 failed). **FAIL for both:** 2nd edition 284 / 19 / 45 (bar 298 / 9 / 41); 1st edition 165 / 11 / 35 (bar 197 / 3 / 12).

What the misses look like: most wrong corners sit on a real frame-band line one line away (13–30 px): the frame is
double and the classifier chose the other line. The km number next to the corner would settle it; no reader for it yet.

**Information only, not a test (the rule was not fixed first and the numbers can be read off the cross-table):**
the two finders fail on different sheets. Answering only when the side finder and version 2 agree within 12 px at all
four corners: 2nd edition 262 same / 3 differ / 83 to a person; 1st edition 164 same / 0 differ / 50 to a person
(4 agree with no current corners). Fewer sheets answered than version 2 alone, but fewer wrong ones.
A pairing rule would have to be fixed before the fresh run and judged there.

Outputs: `work/indochine-100k/corner-finder/sides/` (`lines.json`, `corners-side.json` = v3, `corners-side-v1.json`,
`corners-side-v2.json`).
