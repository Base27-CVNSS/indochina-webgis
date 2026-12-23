# Corner pass by frame size, 2nd edition (rule written 16 Dec, before development)

**Question.** 15 second-edition sheets stop on frame or corner checks because the corner finder took the wrong line (mostly
the outer border, about 170 px outside the neatline; "whole cell" scans 50-75 px). Two hand lists in `grid_trial_561.py`
(`CORNER_ERROR`, `SCAN_SIZE`) work around them. Can the frame size alone find and fix them?

**Witness.** The frame of a standard sheet is 4,414 x 5,917 px (median of 281 placed standard sheets, reference run
`2026-12-16-corpus-o`; 90% within +-12 px). A wrong line moves a side by 50-1,100 px.

**Method CP1 (frozen after development; nothing in it is fitted to the 15 test sheets).**
1. Start from the refined corners (`corners-refined-all-561.json`). A side is off when its length differs from the median by
   more than T px. A sheet with no side off is not touched.
2. For an off sheet, each of the four sides that is not off is an anchor. From an anchor, the other two corners are predicted
   with the median size, at right angles to the anchor.
3. Each predicted corner is snapped to the frame lines in its saved 600 px window: the strongest dark line within +-R px
   of the prediction, across and along; the corner is their crossing. No line, or a prediction outside the window: no fix.
4. A fix is kept only if all four sides then lie within T of the median and every anchor that gives a fix agrees within 3 px.
   Otherwise the sheet keeps its old corners and stays with a person.
5. A fixed sheet then goes through every check of the pipeline as before (S3, S10, S11b, S12, the cell checks).

**Development (T, R and the snap only).** Planted errors on 40 placed standard sheets drawn with seed 20261216: one side's two
corners moved outward by 170 px (20 sheets) or 60 px (20 sheets), the side drawn at random. Recovered = all four corners
within 3 px of the originals. Also: no sheet without an off side changes (by construction).

**Test (once, after freezing).** The 15 sheets: Ha-Lang (W), Kompong-Cham (W), Lang Son (E), Pa-Kha (E), Pa-Kha (W),
Paksane (W), Phsar Oudong (E), Phsar Oudong (W), Phu Diên Châu (E), Quan-Ba (E), Sam-Neua (E), Savannakhet, Svay-Rieng (E),
Thanh-Ba (W), Vang Vieng (W). Truth: the corners of the operator's mask in the live annotation, read at scoring time.
**Pass:** at least 8 of 15 fixed with every corner within 6 px (about 50 m, the routing gate's bar), and no fixed sheet with
a corner more than 6 px off. A wrong fix is a fail whatever the count. Declined sheets stay with a person and do not count
against the rule.
**Then:** if it passes, CP1 becomes a pipeline stage replacing the two hand lists where it fixes a sheet, and the corpus
rerun must pass both routing gates.

## Development (planted errors only; frozen 16 Dec before the test)

| Snap | 170 px planted (20) | 60 px planted (20) |
|---|---|---|
| strongest dark line within +-25 px | 16 right, 2 wrong (18 px: the neighbouring line of the double neatline), 2 declined | 18 right, 1 wrong, 1 declined |
| **frozen corner finder** (`refine_corner_561.refine_one`, frame line bordering the map colour, +-60 px) started at the prediction | **18 right, 0 wrong, 2 declined** | **18 right, 0 wrong, 2 declined** |

Frozen: T = 25 px, snap = the frozen corner finder (step 3 amended: "snapped by the frozen corner finder started at the
prediction"), anchors must agree within 3 px. Declines were all "anchors disagree".

## Test (scored once, 16 Dec): FAILED

Truth: the operator's mask in the live annotation, read at scoring time (`corner-pass-561-test.json`).

| Outcome | Sheets |
|---|---|
| right (every corner within 6 px) | Ha-Lang (W) 2.7 px, Pa-Kha (W) 4.2 px |
| **wrong** | **Quan-Ba (E): 15.8 px** (anchor E; its SE corner was itself 10 px off, and the prediction carried it) |
| declined: no anchor gives a frame of the right size | Kompong-Cham (W), Lang Son (E), Pa-Kha (E), Paksane (W), Phsar Oudong (E), Phsar Oudong (W), Phu Diên Châu (E) |
| declined: no side off | Thanh-Ba (W) (an 18 px corner error is inside the size tolerance) |
| unscored: not public, no mask | Sam-Neua (E), Savannakhet, Svay-Rieng (E), Vang Vieng (W) |

2 right, 1 wrong, 8 declined (8 right required, 0 wrong allowed). CP1 is not used.

**Why (read after scoring).** The planted errors did not look like the real ones. Development moved one side straight
out; the real errors move two or three corners in both directions (Lang Son (E): NE, SE and SW), so no side is a clean
anchor, and an anchor that is a few pixels off passes its error on (Quan-Ba). The size check also cannot see an error
smaller than its tolerance (Thanh-Ba, 18 px). These 15 sheets are now used: a revised pass needs other test sheets.
