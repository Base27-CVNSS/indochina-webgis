# Do the dates of the air photos explain the displaced sheets? (rule, 21 December 2026, written before any date was read for this purpose)

**Status: development.** The ground errors were known, and so were the source notes of 125 sheets read on 8 December (`lineage-100k.md`), which gave the idea. A pass is strong support, not proof.

**Question.** In Cambodia and southern Laos, single-edge sheets without a ground survey are far off (28 of 42 measured over 600 m); elsewhere such sheets are not (7 of 50). Is that because they were drawn from older photos (1945-51) and the others from the IGN missions of 1952-54?

**Sheets.** Every single-edge record whose label in `river-check/labels-2nd.csv` is not "ground survey": both areas, as grouped by `journal/region.py`.
**Reading.** Claude reads the printed source note from a crop of the top left margin. Crops are in random order (seed `photos1`) under a number, without area or error; the sheet's title may show in a few. For each: photo years, mission or agency, mosaic or sketch, any ground survey stated.
**Classes.** *Old*: every photo year is 1951 or earlier. *New*: every photo year is 1952 or later. *Both*. *None*: no photo year, or not legible. A sheet that states a regular ground survey for its largest part is left out.

**Marks,** on measured sheets, old against new, share over 600 m:
- **Pass:** old is at least twice new in each area, and the two areas together give p < .05 (exact test stratified by area).
- **Kill:** elsewhere, old is not higher than new; or stratified p >= .2.
- **Cannot separate:** fewer than 5 measured old or 5 measured new sheets in either area. Then area and date are the same thing in this series, and the dates cannot be shown to be the cause.
- Anything else: unclear.
*Both* is reported on its own.

## Result (21 December, classes saved before scoring, scored once): CANNOT SEPARATE
Readings: `work/photo-dates-100k/classes.tsv` (SHA-256 `5823346f...`), one reader. Script: `scripts/placement/photo_dates.py`. All 106 notes were legible; 3 state a regular ground survey and are left out; 1 gives no photo.

| Area | Photos | Records | Measured | Over 600 m | Median |
|---|---|---|---|---|---|
| Cambodia and southern Laos | old (1945-50) | 45 | 41 | 27 | 956 m |
| | both | 4 | 4 | 4 | 1,214 m |
| | new (1952-54) | **0** | 0 | - | - |
| Elsewhere | old | 8 | 8 | 4 | 592 m |
| | new | 45 | 43 | 3 | 131 m |

The southern group holds no sheet drawn from new photos alone, so area and photo date cannot be told apart there, and the verdict is "cannot separate" as written. The comparison can be made only elsewhere: 4 of 8 against 3 of 43 (Fisher p = .008), in the direction expected. Eight sheets are few, and several lie in the highlands next to the southern group.

## After the result (exploratory)
- **Against ground surveys in the same area** (round 14, `docs/paper-placement/review-2026-12-21-r14/checks.py`): south 31 of 45 against 8 of 25 (p = .005), elsewhere 4 of 8 against 4 of 55 (p = .007). By relief, over 250 m: 10 of 13, against 0 of 30 (new photos) and 3 of 82 (others). So the source does separate from the area here, though not old photos from new ones; the verdict above stands.
- **Share of the tail.** 31 of the 39 far southern sheets, and 35 of all 67, use the old photos in whole or part. The other 8 southern ones are labelled "ground survey": not explained.
- **Relief, no clicks.** Over 300 m from the shift: old or both 9 of 13, new 0 of 30.
- **Exception.** Mu Gia (W), outside this set because its label is "ground survey" (a small part), was read on 8 December as drawn mostly from IGN photos of 1953; relief puts it 1.8 km off, rivers 138 m. Not settled.
- **Why no double-edge sheet is far there:** no double-edge sheet of the 2nd edition is labelled "no ground survey" (109 of 120 "ground survey"); the 1st edition was not checked here.
- **Mosaic against sketch,** old photos, south: 13 of 16 against 14 of 25, p = .18. Not shown.
- **What "old" stands for.** Old photos are R.A.F. missions at 1:50,000 (one French at 1:25,000), new ones I.G.N. missions at 1:40,000. Date, agency, scale and way of working change together; the note cannot say which matters.
