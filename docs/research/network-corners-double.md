# The network corner finder on double sheets (trial, 20 Dec 2026)

**Question.** 37 of the 120 double sheets of the 2nd edition stop because the line finder declines a corner. If the one corner network
(`corner-unified.md`) finds the corners of double sheets instead, are more of them placed, and as rightly?
**Scope.** Double sheets only; single sheets keep the line finder (4 of 228 stop at a corner). The settings follow the edge type. 1st-edition doubles
are not in this trial: their later modules are not built.

## Rule (written before the run)
- **Run.** The modules on saved tiles, with `net_corners: on` and `corners: network` for type double, in a results folder of its own (`VMA_RESULTS`, `VMA_TYPES`).
  Everything after the corners runs again. Nothing else changes: same readers, same checks, same cut-offs. A sheet is answered by the fold that never saw it.
- **Before** (line finder, modules of 20 Dec): 68 of 120 placed; 61 of the 61 that the reference also has are within 100 m.
- **PASS** = all three: (1) more than 68 double sheets placed; (2) at least 99% of the placed doubles that the reference has are within 100 m of it
  (`score/deviation.py`); (3) single sheets keep their decisions, except through the two numbers that are shared by the edition (`scale`, `neighbours`), which are listed.
- Every newly placed sheet and every lost one is listed with its reason. Newly placed sheets that the reference lacks are looked at by eye, not scored.
- A pass earns Tuệ's decision, not a switch.

**Limits known now.** The network was trained on labels from both editions, with folds; the round 4 clicks (`blind-clicks-r4.md`) were already scored, so this is
not a blind test of the finder. It tests what the pipeline does with it. The reference is the saved run of 16 Dec, made with hand lists.

## Result (20 Dec 2026, run once, no downloads): FAIL as written, on part 2

| Double sheets, 2nd edition (120) | Line finder | Network |
|---|---|---|
| Stopped at a declined corner | 37 | 2 |
| Placed | 68 | **90** |
| Of those the reference has, within 100 m | 61 of 61 | **77 of 79 (97.5%)** |

1. More than 68 placed: met (90; 27 gained, 5 lost).
2. At least 99% within 100 m: **not met** (77 of 79).
3. Single sheets: met. 204 placed before and after, no decision changed. The shared numbers moved by 0.03% or less.

All 348 sheets: 294 placed (272 with the line finder, 266 in the recorded run).

**The two misses are not corner errors.** Phnom Leach (197 m) and Poste du Lac (116 m) are whole sheets. The network's corners are within 1.3 px of the
reference's on all eight. The two runs give the frame a different width: here it is measured, the sheet's pixels times the scale of a usual scan, 75.19 and 75.12 km (corrected the same day: first put down to the catalogue, which only says
which side is long); the corner boxes
print 400 to 475 and 925 to 1000, which is 75.0, as the reference has it. The old finder hid this fault by declining a corner or failing the sides test.
The tick check let both through: its band is 150 m, and they sit 134 and 101 m off its centre. This was looked into after scoring; the verdict stays FAIL.

**Newly placed, not in the reference, looked at by eye (one look, not blind, by Claude):** Pa-Kha (E), Pa-Kha (W), Ha-Lang (W), Ban-Calan (E), Quan-Ba (E):
the network is on the printed corner on 20 of 20 corners.

**Lost:** Bac-Kan (W), Dong-Hoi (W) and Muong-Phine (E) (tick check, though 5 to 10 m from the reference), Bai-Thuong (W) (sides test, 85 m), Svay-Rieng (E) (a corner
declined; not in the reference, so it is not known whether placing it was right). The first three say the tick check is near its edge on some doubles.

**Next, each on its own:** take the frame's size of a whole sheet from the printed km values, not from the pixels; then run this trial again by the same rule. That second
run will not be blind to these two sheets.

**A lead (not a test).** 39 of the 348 sheets have a frame measured in pixels instead of the standard cell (the catalogue gives the side that extends). With the network on doubles,
20 of them are placed and 19 go to a person, against 35 of the other 309. Most of the 19 fail the tick check, as a frame of the wrong size would. The cause is not
shown sheet by sheet.

## Second trial: frame size from the km printed at the corners (rule written before the run, 20 Dec 2026)

**What is printed.** Double sheets print the km of both lines in the box at each corner (13 of the 39 sheets above). Single sheets print none (26 of the 39), so this does nothing for them.
**Reader (`corner_km`).** The box outside each found corner, as it is and turned upright, read by the general text reader. No expected value. Each edge is printed at two
corners: an edge has a value when one value is read there, at one corner or both, and no other.
**When it counts.** All four edges have a value, west < east, south < north, and height over width agrees with the pixels within 1% (the scale's `shape`).
**What it changes.** Only where the frame was measured in pixels: the printed frame takes its place, if it keeps the edges that the catalogue holds (within 0.5 km). A standard sheet stays as it was.
**Test of the reader.** The ordinary double sheets: the printed frame must be the cell they were already given. Pass: at least 95% of the frames that count are that cell; each other one is looked at.
**Test of the trial.** The three parts above, unchanged (more than 68 doubles placed; at least 99% within 100 m; single sheets unchanged). Not blind to Phnom Leach and Poste du Lac, nor to
the 13 sheets, whose corner boxes were looked at to write this.
**Built on 10 double sheets drawn at random** (seed 20261222), before the full run: the paper is turned white (else the text finder takes each square for text), and lines taller than wide are
dropped (the other number, on its side). Nothing else was changed after looking.

### Result of the second trial (20 Dec 2026, run once, about 5 minutes, no downloads): reader PASS, trial FAIL by one sheet

- **Reader: pass.** Of the 107 ordinary double sheets, 85 give a frame that counts, and all 85 are the cell they were given. Edge by edge: 388 right, 32 not read, 8 another value, and none
  of those 8 got through the four-edge and shape tests.
- **Trial: fail.** 92 of 120 doubles placed (90 without this, 68 with the line finder); 296 of 348 in all. Within 100 m: **79 of 80 (98.75%)**, line 99%. Single sheets unchanged (204).
- **The miss** is Poste du Lac (116 m): its "1000K" was read upside down ("0001") at one corner and not at all at the other, so the measured width stayed. Phnom Leach is now right. Not patched after scoring.
- **New:** Ron (E), within 100 m of the reference; Phsar Oudong (W), not in the reference; its four corner boxes print 550, 587.5, 400 and 450, as placed (looked at by eye, not blind).
- 7 of the 13 long double sheets now have their printed frame.

**The larger cause, found on the way (a lead).** 14 of the 39 measured sheets have the shape of an ordinary sheet within 0.7%; the next nearest is 1.2% (Ron (W), a corner wrong), then 8.6%.
They are ordinary sheets scanned at another resolution, and the code takes a smaller or larger picture for smaller or larger ground (known for Tang Phloch since 17 Dec, `fresh-run.md`).
13 of the 14 go to a person; the other is Phsar Oudong (W), placed here by its printed frame. 11 of them are single sheets, which print no km at the corners, so shape is the witness that serves both types. Whole sheets
(two cells side by side) show the same way: Poste du Lac, Phnom Leach and Luân Châu are within 0.6% of 75 x 50. Not tested.

## Third trial: frame size from the sheet's shape (rule written before the run, 20 Dec 2026)

**Rule.** Only where the frame was measured in pixels, and the print at the corners did not give it. Height over width in pixels, corrected by the edition's `shape`, is compared with two sizes:
- 50 high and 37.5 wide, within 1%: an ordinary sheet. Its frame is the catalogue's cell, whatever the scan resolution.
- 50 high and 75 wide, within 1%: a whole sheet. Its frame is the cell and the one beside it, on the side the catalogue gives.
Anything else stays as measured. The 1% is the tolerance already set for the printed frame. Both edge types.
**Otherwise** as the second trial: network corners and printed km on double sheets, line finder on single ones.
**PASS** = (1) more than 68 doubles placed; (2) at least 99% of the placed sheets that the reference has within 100 m, for double and for single sheets each; (3) no single sheet lost, except through the shared numbers.
**Not blind:** the 14 sheets of ordinary shape and the three whole ones were known by name when this was written. The test that could fail is the ground: the printed ticks (S20) and the reference.
**A check it weakens:** for these sheets S11b (shape against record) can no longer fail, since the shape chose the frame.

### Result of the third trial (20 Dec 2026, run once, under a minute, no downloads): PASS

| 2nd edition | Line finder, measured size | Third trial | With a reference, within 100 m |
|---|---|---|---|
| Double placed (of 120) | 68 | **93** | 80 of 80 |
| Single placed (of 228) | 204 | **213** | 212 of 212 |
| All (of 348) | 272 | **306** | 292 of 292 |

- Shape chose the frame on 15 sheets: 13 ordinary, 2 whole. 9 single sheets are new, all within 74 m of the reference (8 of them within 5 m); none is lost. Poste du Lac is right now.
- Kompong-Cham (W) is new and not in the reference: its corner boxes print 625 and 662.5, 400 and 450, as placed (seen before the rule was written).
- Still with a person though the shape fits: Tang Phloch (E) and Ya Li (E) (too few ticks), Phsar Oudong (E) and Luân Châu (a corner wrong or declined). Shape alone places nothing: the tick check must pass.
- Not a scored run, and not blind (above). A pass earns Tuệ's decision; all three options are still off.

### Are the scans stretched, and does the print agree with the size from shape? (Tuệ's question, 20 Dec; `score/distortion.py`, looked at after the trial)

- **Stretch.** Height over width on ordinary placed sheets: 95% within 0.56% (189 single) and 0.63% (84 double); worst 0.74% and 1.16%. The next real sheet size is 8.6% away, so a stretch
  of this kind cannot turn one size into another. At worst an ordinary sheet misses the 1% and goes to a person. The four corners fit each direction on its own, so an even stretch does not move the placement.
- **Against the printed degrees.** How the gap between ticks and placement grows along each side (median of pairs). Of the 11 sheets placed by shape, 9 agree in both directions, within 132 m over the whole
  side; the size measured in pixels was 1,100 m or more off. Mahaxay (W) has ticks for the width only, over 26% of it (25 m). Poste du Lac's ticks disagree (1,300 m and 1,900 m, 6 and 4 ticks): its corner boxes print 925, 1000,
  450 and 500 by eye, so the ticks are the likelier fault; not shown.
- **What the tick check misses.** S20 takes the median gap, which an error of size, even on both sides of the middle, can leave near zero. A size check like this one would fill that hole. It is noisy:
  on ordinary placed sheets 95% are within 360 m in width and 93 m in height, the worst 1,400 and 1,600 m. No cut-off is proposed yet.
