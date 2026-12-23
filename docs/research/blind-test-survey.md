# Blind click test: does "no ground survey" mean the drawing is off? (rule, 20 Dec 2026, before the draw)

**Why.** The paper's third error, displaced content. In the random sheets clicked so far, single-edge sheets without a ground survey have a median error of 315 m (15 sheets, 4 over 600 m), those with one 134 m (22 sheets, 1 over 600 m). That pattern was found by looking. This test asks whether it holds on sheets not used to find it.

**Sheets.** Live public positions. Single edge by Tuệ's checked labels; survey as read from the note on the sheet (`labels-2nd.csv`).
- **No ground survey:** all 31 that no blind test has shown. (`ground-evidence-look.md` says 32: one of them was shown in a test but never scored.) This is everything left, not a random sample: earlier tests took some suspected sheets first. It stands for these 31 only.
- **Controls, ground survey:** 11 drawn at random, seed `survey1`, from those no blind test has shown and nobody has clicked for any purpose; 3 spares, used when a control gets fewer than 2 points.
- The two kinds are mixed in random order, names hidden.

**The sitting.** The page of the last tests: TODAY is moved 0.8-2 km at random for each point, up to 3 points a sheet, stopping at 2 when both lie on the same side of 600 m. One point in about every 6 sheets is asked again (5 repeats). No edge, survey or error is shown. A sheet's error is the median of its points; it needs 2.

**Marks, scored once.**
- **Pass:** errors without a ground survey rank higher than the controls (Mann-Whitney, one-sided, p < .05), and their median is at least 100 m larger.
- **Kill:** their median is not larger than the controls'. Then the survey note is dropped as a sign of displaced content.
- Anything else: unclear.
- No verdict with fewer than 22 of the 31 or 8 controls scored, or if more than 1 repeat lies over 500 m from its first click.
- Chance of a pass if the earlier pattern is true: about 80% (resampling the earlier sheets).

**Also reported, no mark.** Share over 600 m in each group, with sheets that could not be scored counted as bad; and the river check, whose answer for each sheet is stored in the draw before any click: how many sheets it calls over 600 m are, and how many bad ones it passes. Also the result without the sheets clicked earlier for another purpose.

**Weak points.** One person. Claude has seen the river answers and knows the groups; Tuệ knows the question but not which sheet is which. Sheets without a ground survey lie mostly in other country (Cambodia, Laos), where points may be harder to find, so wrong matches could differ between the groups; the number of sheets that could not be scored is reported for each.

Script: `scripts/indochine100k/blind_survey.py`.

## Result (20 Dec, clicks committed before the score, scored once): KILL
| | Scored | Median error (95%) | Over 600 m | Could not be scored |
|---|---|---|---|---|
| No ground survey | 29 of 31 | 186 m (128-250) | 5 | 2 |
| Ground survey (controls) | 11 of 11 | 232 m (146-323) | 0 | 0 |

Mann-Whitney p = .78. The sheets without a ground survey are not worse as a group, so **the survey note is dropped as a sign of displaced content**. The test was valid: repeats 0, 2, 65, 81 and 192 m. Without the 3 sheets clicked earlier for another purpose: 157 against 232 m, p = .92.

**The tail.** All 5 sheets over 600 m lack a ground survey: Haute Sé Kong (E) 3,640 m, Ban-Poung (E) 2,042, Ban Phone (E) 2,041, Cheom Ksan (W) 1,439, Haute-Sé Kong (W) 770. With 11 controls, 5 against 0 can be chance (Fisher p = .18, worked out after the score). It is not a result.

**The river check (no mark set beforehand).** It answers on 36 of the 40 scored sheets. It calls 3 over 600 m, and all 3 are; it passes 33, and none is over 600 m (so at most 8.7% could be, 95%). On the 4 where it gives no answer, 2 are over 600 m. Two limits: its 3 calls are the 3 sheets clicked earlier, so they were known to be bad; and on older clicks it missed about half of the bad sheets. The 33 passes are the new part.

**What it changes.**
- The pattern in `ground-evidence-look.md` (315 against 134 m) did not hold on fresh sheets. That page is corrected.
- 66 of the 117 position warnings in `river-check/labels-2nd.csv` rest on the survey note alone; on 48 of them the rivers agree within 300 m. They need another reason or should go. Tuệ decides.
- The manuscript's lines on provisional sheets (5.6, Figure 5) and on warnings (5.7) lean on this note and must be redone with this result.

**Warnings, done 20 Dec (Tuệ's yes):** `scripts/placement/warnings_v2.py` writes `labels-2nd-v2.csv` (local): 48 sheets to "no problem found", 18 to "not checked"; 51 warnings left. Version 1 is kept, since the paper's old numbers read it. The site is not touched. The release builder still reads version 1; switch it when the release is rebuilt.
