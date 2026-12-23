# 2nd edition: place a sheet only when its own print supports the cell (rule, 16 December 2026)

**Why.** The 2nd edition accepted the catalogue's cell unless something contradicted it. 6 of the 311 placed sheets had nothing in print behind them. Tuệ's choice: make the print decide.
**Not a test.** The number 6 was known before this rule, so this is a design change after results (development).

**Rule.** After the flagger, a sheet is placed only if (a) the tick reader accepts at least one expected grade label on each axis, or (b) the sheet's box in the printed assembly diagram gives the catalogue's cell.
Otherwise it goes to a person with the signal "S18 no support in print". No cut-off is fitted; readers and thresholds stay as they are.
**Must hold.** The gate passes. No sheet moves from person to placed. Every change in the 1st edition (its twin check uses the placed 2nd-edition sheets) is listed.
**Also scored.** The planted wrong cells of Table 3 (one and two cells away) under the new rule, against 36 and 37 of 1,308 missed before.
**Limit.** One label fixes a value on an axis, not which half of the sheet it is.

## Result (16 December 2026, run `2026-12-16-corpus-m`, development)
- 2nd edition: **311 -> 305 placed, 37 -> 43 to a person.** The six: Bai-Thuong (W), Dô-Son (W), Hà Giang (E), Luc-An-Chau (W), Muong-Tè (W), Ron (W). No sheet newly placed, none moved.
- 1st edition: no change (188 placed, same evidence).
- Planted wrong cells let through, of 1,308: one cell away **36 -> 0**; two cells away **37 -> 1** (An Khê (E), two rows north).
- Cost: the river check puts five of the six within 100 m of their place (no answer on Dô-Son (W)), so the stops are false alarms: 12 -> 18 of 327.
- The six stay public from the earlier run. Nothing on the site was changed.
- Found on the way: the paper called the tick labels kilometres. They are grades of longitude and latitude. Corrected.
