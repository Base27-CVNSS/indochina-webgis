# Are the provisional sheets in another coordinate frame? (15 December 2026, development, after the scores)

**Tuệ's question:** do sheets printed "Édition provisoire" use coordinates that differ from the final sheets, and is that
why they are off? **Answer:** they are the worse sheets, but not by a shared shift. `provisional.py`; the flag is a machine
reading of the margin (119 of 337 public sheets; 3 sheets have no card).

| Sheets | Version | Provisional: median, over 600 m | Others | Fisher p |
|---|---|---|---|---|
| Random samples | as scored | 304 m, 5 of 21 | 190 m, 1 of 28 | 0.07 |
| | without doubted clicks | 253 m, 4 of 20 | 175 m, 0 of 27 | 0.03 |
| All clicked (suspects included) | as scored | 462 m, 19 of 47 | 196 m, 5 of 40 | 0.004 |
| | without doubted clicks | 444 m, 18 of 46 | 185 m, 4 of 39 | 0.003 |

- **No shared shift:** the middle sheet offset of the provisional sheets is 31-37 m west and 14-57 m south.
- **Few blocks:** of 18 bad provisional sheets, 5 have a spread under half their mean offset; on 13 it changes across the
  sheet. Three points a sheet cannot describe more than that.
- Likely cause, not tested: compiled from air photos with few ground points, inside a correct frame.
