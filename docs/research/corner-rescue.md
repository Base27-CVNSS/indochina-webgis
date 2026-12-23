# Rescue declined corners: two tries, rules fixed before any score (17 Dec)

**Why.** `fresh-e`: 41 2nd-edition sheets go to a person for S3 (a corner declined by the 9-start vote of version 2). MapEdge as published (10 Dec) and our side finder v3 (16 Dec, `side-finder.md`) both failed their bars as whole-edition finders. Two ideas not yet tested on the declined sheets alone.
**Sheets.** The 41 S3 sheets of `fresh-e` (2nd edition). **Corners scored:** only the corners the vote declined, on sheets that have a saved reference corner (`work/indochine-100k/corners-refined-all-561.json`, Tuệ-checked, in vma-indochine). The corners the vote answered are kept as they are.
**Error.** Pixel distance to the reference corner; 12 px is about 100 m on these scans (the limit used for wrong accepts since 3 December).

## Try 1: side finder v3 for the declined corners only (frozen as it was on 16 Dec)
Corner = the side finder's `corners-side.json` (v3) value for that corner. No new code, no tuning.
**Pass (fixed now).** Of the declined corners with a reference: **at least 90% within 12 px, and none worse than 40 px**.
Caveat stated up front: on 16 Dec I read the side finder's cross-table with version 2 (information only), so the 41 are not blind to that table; v3 itself was not tuned on them.

## Try 2: the printed label picks the line when the corner is ambiguous
For a declined corner, candidates = the lines the side finder found near it (`lines.json`, long-line peaks on the two sides that meet there). Each candidate pair gives a corner. The chosen corner is the one where the sheet's frame, rebuilt from the three other corners (parallelogram), is closest, **and** whose implied ground position puts the sheet's accepted printed ticks within the frozen S20 band (+521 m ±150, −33 m ±150). Ticks from the combined rule (old finder, label finder). If no candidate meets both, the corner stays declined.
Developed on sheets that are placed and not among the 41 (to fix the candidate count and the distance limit; the band is frozen). One look at the 41, one score.
**Pass (fixed now).** Of the declined corners with a reference: **at least 90% of the corners it answers are within 12 px, and it answers at least 12 of the 41 sheets' declined corners** (version 2 answers 0 of them by definition).
If both pass, Try 1 is used first and Try 2 only where Try 1 declines or disagrees by more than 12 px. Either way, a rescued sheet still goes through S10, S11b, S12, the cell vote and S20.

## Try 1 result (17 Dec, scored once): FAIL
41 sheets, 80 declined corners; the side finder (v3) answers 66, no answer on 14.
Within 12 px of the reference: **56 of 66 (84.8%; mark 90%)**; **8 over 40 px** (mark: none). Error list: 56 corners within 9 px (median 1.9 px), then 15.4, 15.8, 59, 71, 76, and five at 166–179 px (the other line of the double frame, as on 16 Dec).
Not used. The side finder is accurate where it picks the right line and badly wrong where it picks the other one; nothing in it can tell which, so Try 2 (the label and the ticks pick the line) is the right next test.

## Try 2: development and the constants fixed (17 Dec, before the test; script `scripts/indochine100k/corner_rescue.py`)
Development set: 60 placed sheets (not among the 41), one corner hidden at a time (240 corners, seed 20261220), truth = the reference corners. Predicted corner = other three corners as a parallelogram (a + b − opposite).
Parallelogram error: median 5.7 px, p90 10.9, p95 12.8, max 21.8. A candidate line pair within 12 px of the truth exists for 226 of 240 corners; the candidate nearest the prediction is within 12 px for 224 (93%); 12 corners have no candidate at all (the side finder found no line pair near).
**Fixed now:** candidate window 250 px; candidates farther than **30 px** from the prediction are dropped (about 1.4 × the worst development error); a candidate is taken when the placement its corner gives passes the frozen S20 band (old finder or label finder on all harvested ticks). Constants are not changed after this commit.
**Scope under the rule as written:** the parallelogram needs three answered corners, so only the 15 sheets with exactly one declined corner are touched (14 with two, 11 with three, 1 with four stay declined); the band needs at least 2 ticks per axis from either finder, which 12 of those 15 have. So at most 12 corners can be rescued, exactly the bar of 12; the pass needs every one of them, with at least 90% within 12 px.
**Scored once on the 41 (run `corner_rescue.py test`).** Reported with it: the sheets rescued, their errors, and the scores under both tries together.

## Try 2 result (17 Dec, scored once): FAIL
Of the 15 sheets with exactly one declined corner: **8 rescued** (bar: at least 12), 4 had no candidate that passes the band, 3 had no candidate within 30 px of the prediction. Sheets with 2, 3 or 4 declined corners (26) are untouched by the rule.
Errors against the reference corner: Pho Bình Gia (W) 1.3, Lang Son (W) 1.6, Lovéa (E) 2.0, Pailin (E) 2.5, Lao-Kay (W) 2.6, Kampot (E) 3.2, Ron (W) 3.2 px, and **Paksane (W) 59 px**. Within 12 px: **7 of 8 (87.5%; mark 90%)**. Both parts of the bar are missed.
Information: the one bad corner (Paksane (W)) sat 6 px from the parallelogram prediction and passed the band, so the other three corners of that sheet, or the sheet's shape, are off, not the candidate choice. Paksane (W) also had S10 (opposite sides) against it earlier.
## Both tries
| | corners rescued | within 12 px | verdict |
|---|---|---|---|
| Try 1 side finder v3, all declined corners | 66 of 80 answered | 56 (84.8%), 8 over 40 px | FAIL |
| Try 2 parallelogram + ticks, single-declined sheets | 8 of 80 | 7 (87.5%) | FAIL |
Not used; S3 stays. The 41 stay with a person. The 7 good rescues (1.3-3.2 px) show the idea works where it reaches; its reach is the limit (single-declined sheets with ticks). A change would be a new rule on new sheets: the 1st edition has no tick witness, so this applies to the 2nd edition only.

## Look at the 8 worst Try 1 misses (17 Dec, Claude's read of the pictures; Tuệ to confirm)
Pictures: `work/placement/looks/doubleframe/*.png` (green = reference corner, red = side finder; 700 px window).
**In 7 of the 8 the reference corner is the one off the frame, not the side finder.** Quan-Ba (E) NW and SW, Ha-Lang (W) SE, Lang Son (E) NE and SW: the green circle sits on the outer heavy border line (a second line about 170 px outside); Kompong-Cham (W) NE and SW (71, 76 px): the green circle sits in the blank margin or inside the label box, on no line at all. In every one the red circle sits exactly where the sheet's two corner labels meet (for example "1700K" and "587K.5"): the inner corner of the label box. The 8th, Paksane (W) SW (59 px), is open: the map has no bottom line there; red sits on a short tick.
**A rule a person can state:** the frame corner is the inner corner of the corner label box, where the grid line named by the vertical "…K.5" label crosses the grid line named by the horizontal "…K" label. The km number settles the double line, as Tuệ said.
**What it changes (information; no bar is moved):**
- Try 1 was scored against `corners-refined-all-561.json`. If the 7 are counted for the side finder, 63 of 66 are within 12 px (95.5%); Paksane (59 px) is still over the 40 px line. The verdict as fixed stays FAIL, and nothing is adopted on this.
- The reference placement is not touched: all four sheets (Quan-Ba (E), Ha-Lang (W), Lang Son (E), Kompong-Cham (W)) went to a person in `corpus-o` (S10, S11b, S12), so none is in the 479.
- The 16 Dec side-finder and the 17 Dec unified-finder verdicts were scored against the same file. Their "differ" corners may include the same kind of reference fault. Not checked yet; it needs a corrected truth, not a new bar on the old file.
**Next:** Tuệ confirms the 8 pictures; then a corrected truth for the declined sheets (the label-box rule, checked by eye on a sample) before the next frame test.

## Corrected truth: every corner where the side finder and the reference differ (17 Dec, rule fixed before the look)
Tuệ confirmed (17 Dec): **red (the side finder) is the true corner** on the 8 pictures above.
**Scope.** All 2nd-edition corners where the side finder (v3) answers and differs from `corners-refined-all-561.json` by more than 12 px: 34 corners on 23 sheets (of 1,292 compared; 12-40 px: 12, 40-100 px: 11, over 100 px: 11). 8 are the ones already looked at; the other 26 are looked at now, in contact sheets (350 px windows, green = reference, red = side finder).
**Label for each corner (Claude reads, Tuệ confirms):** `red` = the red circle is at the inner corner of the corner label box (where the "…K" and "…K.5" labels meet) or, where the sheet has no label box there, at the inner rim of the frame; `green` = the green circle is; `neither`; `both off by the line width` (error under about 15 px with the lines two or three px wide). The corrected truth for these corners is the labelled one; for every other corner the reference stands (the two finders agree within 12 px, so a fault in both is not looked for here).
Stated limit: one reader, and corners where both finders are wrong in the same way are not found.

## Result of the look at the other 24 differing corners (17 Dec, Claude's read; pictures `work/placement/looks/differ26/page1-3.png`, `index.json`)
| Reading | corners |
|---|---|
| red (side finder) right: label-box corner (Phsar Oudong (W) NW, NE; Mon-Cay (E) SW; Svay-Rieng (E) NW; Cam Pha ouest (W) NE, SE; Phsar Oudong (E) SW; Pa-Kha (E) NE (probable)) | 8 |
| red right by the outer-line pattern (green on the outer heavy line; red not in the window): Phu Diên Châu (E) SE, SW; Sam-Neua (E) SW | 3 |
| green (reference) right: Lao-Kay (W) SE, Söng Cau (E) NW, Kratié (W) NW, Lạc Ninh (W) SW, Moung (E) NW, Thanh-Ba (W) SW, Dô-Son (W) SW | 7 |
| unclear (two lines within 15 px, or no label box): Napé (W) SW, Diên Biên Phu (E) NE and SE, Pa-Kha (W) NE; Svay-Rieng (E) SE and SW (590 px apart: not seen at this window) | 6 |
With Tuệ's 8 (red): **red right on 19 of 32 corners, the reference on 7, 6 unclear** (2 more corners on the five sheets of the first look were not viewed). So where the two disagree by more than 12 px, the side finder is right about three times as often as the saved reference.
**Reference placement.** Only one of these sheets is in the reference's 479: Mon-Cay (E) (SW corner 24 px, about 200 m, off the frame in the saved corners). All others went to a person in `corpus-o` (S10, S11b, S12, S6).
**Information, no bar moved.** The unified network (trained on the saved corners as labels) differs from the saved file by more than 12 px on 18 sheets; 13 of them are among the 23 sheets where the side finder also differs from it. Two finders built differently, one trained on that very file, disagree with it on the same sheets: that points at the file. The verdicts of 16-17 Dec (side finder, unified finder) were scored against it and stand as run; whether they would pass on a corrected truth is a new test.
**Not done, and why.** Re-scoring them on the corrected truth now would use a truth I built by looking at where they disagree. A clean test needs a truth fixed first and independent of them: Tuệ's blind clicks on fresh 2nd-edition sheets (the October method), or the label-box rule checked by Tuệ on a random sample of all corners, not only the disagreements.
