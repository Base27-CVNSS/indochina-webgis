# Blind click test: is a sheet the machine clears really in place? (rule, 21 December 2026, before the draw)

**Why.** On 15 December rivers and hills together cleared 401 of 556 public sheets (`error-map-2.md`). Of 111 with ground clicks 4 were over 600 m, 2 allowed: failed.
A look on 21 December, answers known, puts those 4 down to wrong clicks (`remeasure-16.md`). That is a lead found by looking. This test asks it on sheets not used to find it.
If it holds, a person measures only what the machine does not clear, plus a small random sample.

**The machine's rule** is that of `error-map-2.md`, unchanged, on the readings saved then: at least 3 supported readings, at least half of the sheet's readings supported, median at most 300 m.

**Sheets.** Cleared, never shown in a blind test, never clicked on the ground for any purpose, and not moved by over 100 m since the readings: 171.
**60 drawn at random**, seed `cleared1:draw`, and 8 spares, one for each sheet left with fewer than 2 points. Names hidden. Positions: run g, as live on the site.

**The sitting.** The page of the last tests: TODAY is moved 0.8-2 km at random for each point, up to 3 points a sheet, stopping at 2 when both lie on the same side of 600 m;
8 points asked again. No error is shown. A sheet's error is the median of its points; it needs 2.

**The look, only for sheets over 600 m.** For each of their points over 600 m, three unlabelled pictures in random order: the old map with today's rivers, or relief where there are none,
(a) at the sheet's place, (b) moved to the click, (c) a decoy, moved as far as the click but at least 60 degrees another way. The person picks the one that fits, or none. Mixed in: as many control points, from
sheets of earlier tests with a miss under 150 m, their "click" moved by a distance drawn from the far points; at least 90% of these must be answered with the sheet's place, or the look is not used.
- Sheet's place picked: that point counts as under 600 m. Click, decoy or none: it stays as clicked.
- A sheet is **off** when at least half of its points stay over 600 m.
The page for the look is built only if needed, to this text.

**Marks, scored once.**
- **Pass:** no scored sheet is off. With 60 scored, the true share is then under 4.9% (95%, one-sided).
- **Unclear:** 1 or 2 off. **Fail:** 3 or more off (5%): the machine may not clear a sheet by itself.
- No verdict with fewer than 50 scored; void if more than 2 of the 8 repeats lie over 500 m from their first click.
- Chance of a pass if the true share is 1%: 55%; if 3.6%, as clicked in December: 11%; if 9%, as for all random sheets: under 1%.

**Also reported, no mark:** the count as clicked, before any look, always beside the settled one; median error; sheets that could not be scored, and the count if they were all off; by edge type.

**Weak points.** One person clicks and looks. Tuệ knows that all sheets drawn are cleared ones, but sees neither place nor error. The look can only remove far points, never find a near one that is
wrong, so it can only flatter the machine. The look's rivers and relief are the machine's own sources: the look settles whether the click was wrong, not whether those sources are. 401 cleared sheets had 230 already used, some
picked because they looked bad, so the 171 stand for the fresh ones only. A pass does not show the 2% asked in December; that takes about 150 sheets.

Script: `scripts/indochine100k/blind_cleared.py`.

## Result (21 December 2026; clicks, then key and answers committed before each score; scored once): UNCLEAR
| | |
|---|---|
| Scored | 60 of 60, no spare used |
| Median error | 164 m (140-180); single 141 m (21), double 178 m (39) |
| Over 600 m, as clicked | **2 of 60**: Muong-Tè (E) 609 m (135, 609, 3,005), An Diêm (E) 1,219 m (62, 1,747, 1,219); true share under 10.1% (95%, one-sided) |
| Repeats | 19, 36, 40, 40, 63, 268, 2,390, 19 m: valid (1 over 500 m, 2 allowed) |
| The look | controls 3 of 4, 90% needed: **not used**, so 2 stand as off |

The control missed was answered "none or cannot tell": Kompong-Cham (E), flat ground with hardly a hill. The rule for relief lets such ground in, a fault of the page.
**Not used, for the record:** on An Diêm (E) the sheet's place was picked at both far points; on Muong-Tè (E) the click at 609 m, none at 3,005 m. Used, it would leave 1 off: unclear as well.

**What it says.** The machine's clearing is not shown safe, and not shown unsafe. 2 of 60 is no worse than the 4 of 111 of December and less than the 11 of 119 of all random sheets, a gap that may be
chance (Fisher p = 0.22, worked out after the score). December's lead, that its 4 misses were all wrong clicks, is not confirmed: here 1 of 2 may be.
**Use.** Sheets are still not cleared without clicks. To show 2% needs about 150 sheets with none off; 111 fresh cleared sheets are left.

## How much can the machine take? (21 December 2026, development; `scripts/indochine100k/check_share.py`)
All blind tests together, 335 measured sheets, errors as clicked, positions of run g. The machine's rule is that of December, unchanged.

| The machine says | Sheets | Measured | Median | Over 600 m (95%) | Not yet measured |
|---|---|---|---|---|---|
| In place | 400 (71%; first given as 401, one of them outside the 566) | 242 | 158 m | 10: 4% (2-8) | 159 |
| Cannot tell | 109 (19%) | 55 | 403 m | 19: 35% (22-49) | 54 |
| Off | 46 (8%) | 38 | 1,203 m | 30: 79% (63-90) | 8 |
| No reading | 11 (2%) | | | | |

The human part, 165 sheets (29%), would hold roughly 8 in 10 of the bad ones. Not random: several tests took suspected sheets on purpose, which raises the last column of shares; the counts of bad sheets must not be read as a total for the series.
