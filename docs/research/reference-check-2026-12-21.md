# Blind check of the reference on the full run's misses (rule, 21 Dec 2026, before the draw)

**Why.** The full run (`full-run-result-2026-12-21.md`) has 476 of 481 sheets within 100 m of the corrected reference: 98.96%, under the 99% line. On four of the five misses the sheet seems to speak against the reference. Claude knows which answer is which, so a person checks blind.

**What is asked.** On each miss, find what the run and the reference disagree on.

| Sheet | Disagree on | Asked |
|---|---|---|
| Phat-Diêm (E) | NW corner 13 px, SW corner 29 px | corner page |
| Thanh-Hoa (W) | NE corner 14 px | corner page |
| Phan-Rang (W) | south edge: run 654.5 km (from the print), reference 650 | number page, SW window |
| Phu-Gia | west edge: run 225.2 km (from the pixels), reference 225.0 | number page, NW and SW windows |
| Pak-Hin-Boun (E) | NW corner | not asked: settled blind on 20 Dec (`blind-clicks-reference.md`), the reference stands and the run is wrong |

**Corner page.** The 3 doubtful corners and 9 ordinary ones: one corner each from 9 other placed 1st-list double sheets, where the run and the reference agree within 3 px (seed 20261228). 480 px of the scan at full size, the centre up to 60 px off the midpoint of the two answers, shuffled. The page shows the corner's name only. The click is the corner of the map's own frame, where the map picture ends. "Can't find" is allowed.

**Number page.** The 3 doubtful windows and 9 ordinary ones: one corner window each from 9 other placed 1st-list double sheets where the run read a km number and the run and the reference have the same frame (seed 20261229). The whole 600 px corner window, shuffled, corner name only. Type every km number printed in the window, as printed (for example `654K,500` or `300`), or leave it empty if there is none.

**Reading, fixed now.**
- **Corner page counts** if at least 8 of the 9 ordinary clicks lie within 12 px of the agreed corner. A doubtful corner is put right in the reference if the click is within 12 px of the run's corner and more than 12 px from the reference's. Otherwise the reference stands.
- **Number page counts** if at least 8 of the 9 ordinary windows include the known number (within 0.05 km).
  - Phan-Rang (W) is put right if the SW window reads 654.5 and not 650.
  - Phu-Gia is put right if a west window reads 225.2. The reference stands if one reads 225 and none reads 225.2. If neither window prints the west edge, the reference stands and the sheet stays open.
- A page that does not count changes nothing.
- The changes go in a new file, `work/placement/inputs/reference-fixes-2026-12-21.json`; the old one is kept. Only scoring reads it.
- **The 99% line does not move, and the full run's mark stays missed as written.** The corrected figure is reported beside it, as a check of the reference, not of the run.

**Weak points.** The correction comes after the run's score; the 20 Dec one came before. Tuệ has clicked Phat-Diêm (E) and Thanh-Hoa (W) before (20 Dec help clicks), and knows that doubtful windows are in each set, not which. One person, 5 windows that matter.

Script: `scripts/placement/reference_check.py`.

## Result (21 Dec, answers committed before the score, scored once)
**Both pages count.** Corners: 9 of 9 ordinary clicks within 12 px of the agreed corner (largest 2.0 px). Numbers: 9 of 9 ordinary windows include the known number.

| Sheet | Asked | Tuệ | Outcome |
|---|---|---|---|
| Phat-Diêm (E) | SW corner | 2.0 px from the run, 27.1 from the reference | reference put right |
| Phat-Diêm (E) | NW corner | 0.7 px from the run, 13.8 from the reference | reference put right |
| Thanh-Hoa (W) | NE corner | 0.9 px from the run, 14.5 from the reference | reference put right |
| Phan-Rang (W) | SW numbers | `300 654,5` | south edge put right: 654.5 |
| Phu-Gia | NW and SW numbers | `50 225`, `100 225` | **the reference stands: the print says 225, the run's 225.2 is wrong** |

Fixes: `work/placement/inputs/reference-fixes-2026-12-21.json` (scoring only; `score/full_run.py` reads it when `REF_FIXES` is set).

**Against the reference with these fixes: 478 of 481 within 100 m (99.4%).** As written, the full run's mark stays missed (98.96%). The fixed figure is a check of the reference, made after the score.

| Still over | From the reference | Why |
|---|---|---|
| Phan-Rang (W) | 298 m | the run puts the east edge at 337.2 km, from the sheet's width in pixels; the reference has 337.5. The east number was not asked |
| Phu-Gia | 197 m | the run puts the west edge at 225.2 km, from the width in pixels; the print says 225 |
| Pak-Hin-Boun (E) | 114 m | the run's NW corner is wrong (blind, 20 Dec) |

**What it shows.** Two of the three real misses have the same cause: on a sheet whose size is not the standard one, the run takes the edge with no printed number from the width in pixels, and it lands 0.2–0.3 km off. Where the print gives the number, the print was right in both cases asked. This is a fault in the run, to fix and test on other sheets, not here.
