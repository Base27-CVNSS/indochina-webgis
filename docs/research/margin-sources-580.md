# Margin source notes of all 580 sheets, read by OCR (22 December 2026)

**Question.** Can the source note printed in the top-left margin (how the sheet was drawn, and from which air photographs) be read automatically for the whole series?
**Answer.** Yes. PP-OCRv5 on the top-left margin crop of every sheet, then a word rule: the kind of source agrees with the earlier hand reads on 113 of 118 sheets (96%), the photo dates on 100 of 102 (98%).
**So what.** Bet 2: the source of each sheet, which goes with its large errors (Tables S22, S23), is now known for the whole series without a person, and can set the order of checking (improvements item 8).

**Method.** Crop: x 0 to 55% of the width, y 0 to the NW corner + 40 px (12% of the height where no corner is known), full resolution, tiles from the tile host only (about 6,000 tiles). OCR: PP-OCRv5, no training. Rule (`work/margin-sources-580/classify.py`): mosaic if "mosaïque"; sketch if "esquisse"; survey if a regular or ground survey, survey brigades, "travaux exécutés" or photogrammetric restitution is named; *updated* only if a correction or update is made from photographs (a "correction partielle" on the ground counts as survey, as in the hand reads); photo dates old if R.A.F. or a year 1945–50 is given with the photographs, new if 1951–56. Accents removed and common OCR slips (ecécutés, trapaux) mended.

**Development.** The rule was written from the vocabulary of the notes and changed twice after comparing with the 231 hand reads (photos alone no longer make an update; ground corrections count as survey). The agreement is therefore not a test.

**Result (580 sheets).**

| Edge | Survey | Survey, updated from photos | Air-photo sketch | Mosaic | Photo only | None read |
|---|---|---|---|---|---|---|
| Single (235) | 35 | 65 | 108 | 23 | 3 | 1 |
| Double (340) | 197 | 26 | 1 | 0 | 1 | 115 |
| Odd (5) | 1 | 1 | 0 | 0 | 1 | 2 |

Photo dates, second edition: single edge old 70, new 101, both 27, none 37; double edge old 6, new 11, none 108.
Of the 118 with no note read, 116 are first-edition sheets, many of which print no source note.

**Disagreements with the hand reads (5 + 2).** Two hand "survey, updated" read as sketch, one "other" as sketch, one sketch as survey, one "other" as survey; two "new" photo dates read as both. Not looked at one by one yet.

**Files.** `work/margin-sources-580/` (`classes-ocr.json`, `classify.py`, `ocr.py`); OCR outputs per sheet in `ocr/`; the crops stay in the session scratchpad and are not kept (they can be cut again from the saved tiles).

**Correction (23 Dec 2026).** The photo dates take every year from 1944 in a note that names photographs, so on ground surveys they can be the years of the field work (Trapéang Chong (W) and (E), Pursat (E), Cam Ranh). Use the dates only for sketches and mosaics; for ground surveys use the kind alone (`docs/paper-placement/journal/sources.py`).
