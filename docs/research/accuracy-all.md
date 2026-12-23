# How accurate are all the public sheets? (plan, 15 December 2026, written before the numbers)

**Question.** One accuracy statement per edition for the positions on maparchive.vn, and the evidence for every sheet.
No new click, nothing moved. Development: every click has been scored before.

**Scored:** the public placement. Sheet error = median of its points' errors; 2 points or more.
**Samples:** only sheets drawn at random or taken whole. Sheets clicked because they were suspected (`blind-flags`,
`blind-neighbours`, `blind-windows`) and the grid-line sample (best-fitting sheets only) stay out.
**Weights**, so each group counts by its size, not by how many were clicked:
- 2nd edition (`blind-561`, `blind-print`): *warned* = no or rough ground survey, river flag or patch rule (never a click);
  *passed* = ground survey and river check within 300 m; *rest*.
- 1st edition (`harm-test-325`, `blind-print`, `blind-mixed`): *machine* = placed by machine from its print;
  *typed or twin*; sheets the run does not place are outside the statement and counted.
95% intervals: 10,000 resamples within groups, seed 561.
**Three versions:** (1) every click as scored; (2) without the clicks the referee puts wrong with the sheet in place;
(3) also without the 18 doubted clicks still open. (2) and (3) can only lower the error, since only far clicks are doubted:
(1) stays the headline and (3) is the lowest it could reasonably be.
**Every sheet:** a table with its best evidence: blind points, the river check's offset, its warning, or nothing.

## Result (15 December 2026; D; `river-check/accuracy-all.json`, every sheet in `accuracy-all.csv`)

| Edition | Version | Sheets | Median | Over 300 m | Over 600 m | Over 1 km |
|---|---|---|---|---|---|---|
| 2nd, 337 public | as scored | 49 | 199 m (144-259) | 31% | 12% (4-19) | 12% |
| | without settled wrong | 48 | 194 m (141-259) | 30% | 10% (2-18) | 8% |
| | without all doubted | 47 | 181 m (131-259) | 28% | 8% (2-16) | 8% |
| 1st, 188 of 219 public | as scored | 70 | 160 m (133-181) | 26% | 8% (2-16) | 1% |
| | without settled wrong | 70 | 160 m (133-181) | 23% | 8% (2-16) | 1% |
| | without all doubted | 66 | 145 m (129-177) | 19% | 4% (0-9) | 1% |

- 2nd edition by group: warned 309 m, 5 of 18 over 600 m; passed 190 m, 1 of 28 (Gia Ray (E), doubted); rest 108 m, 0 of 3.
- 1st edition: machine 151 m, 3 of 38; typed or twin 168 m, 3 of 32. 31 public sheets the run does not place: no figure.
- Evidence per sheet: blind points 177 (some on sheets picked because suspected), river check only 289, neither 90.
- Not covered: sheets where two features could not be found (about a quarter of those drawn).

## After the first edition was rewritten (15 December 2026; D)
The 188 first-edition sheets the run places now carry the run's placement (`publish-325`). Doubted clicks are matched by
their offset on the positions they were judged on (`publish-325/live-before.json`); before this fix they silently
stopped matching once a sheet moved. Rerun on the old positions, the script reproduces the figures above.

| 1st edition, public | Sheets | Median | Over 300 m | Over 600 m | Over 1 km |
|---|---|---|---|---|---|
| as scored | 70 | 143 m (118-179) | 23% (12-33) | 6% (1-13) | 1% (0-3) |
| without all doubted | 66 | 135 m (116-171) | 19% (9-29) | 4% (0-9) | 1% (0-2) |

Second edition unchanged.
