# Scoring the live positions again, and the type of each error (21 Dec 2026)

Tuệ, 21 Dec: "when done redo scoring and the error type". Development: no new click; every point has been scored before on earlier positions. What is new: the positions are read back from the live site after the load of run f, and the sheets placed with help are scored too.

**Samples.** *Random*: sheets drawn at random in the blind tests (`blind-561`, `blind-print` 2nd edition; `harm-test-325`, `blind-print`, `blind-mixed` 1st). *Survey*: the 42 sheets of 20 Dec. Sheet error = median of its points, two points or more.

**Type of error, rule (written before the numbers).** For every sheet with two points or more, in this order:
1. **Wrong cell**: the points agree on a shift of 20 km or more.
2. **Frame**: a known error of the frame (blind corner clicks or a misread number) of over 100 m.
3. **Good**: sheet error 300 m or less. **Fair**: over 300, up to 600 m.
4. Over 600 m: **whole sheet shifted** if every point lies within 300 m of the points' mean offset; **part of the sheet** if at least one point is 300 m or less and at least one over 600; **mixed** otherwise.
With two or three points a sheet, types under 4 are a description, not a test. One wrong match by the operator can make "part of the sheet".
Origin is judged on all sheets together: the median offset east and north, with a 95% interval over sheets.

## The load (21 Dec, Tuệ: "publish this georef to vma first so i can check from there")
564 of 566 sheets written with `georef_write.mjs` (0 refused), read back: all 564 equal what was sent; no sheet changed between public and draft (553 of the written ones public, 11 draft). Undo copy: `~/Work/Projects/vma-snapshots/261221-100k-live-before-run-f.json`; every sheet also keeps its history on the site. Largest move of a corner: 276 m (Pho Bình Gia (W)); 481 sheets within 20 m. 13 sheets carry their traced outline.
**Held at their old position:** Plaine des Jarres (E) (225 read as 226, 1 km off in run f) and Pak-Hin-Boun (E) (NW corner about 114 m off by blind clicks).

## Result (read back 21 Dec 2026, 15:32; development)
| Random sheets | Sheets | Points | Median (95%) | Over 600 m |
|---|---|---|---|---|
| All | 119 | 346 | 172 m (144–207) | 11: 9% (5–16) |
| Single edge | 38 | 113 | 181 m (133–282) | 6: 16% (6–31) |
| Double edge | 81 | 233 | 165 m (142–214) | 5: 6% (2–14) |
| Placed with no person | 113 | 329 | 165 m (142–197) | 11 |
| Placed with help | 6 | 17 | 252 m (127–358) | 0 (0–46%) |

13 more drawn sheets have fewer than two points; if all failed, 24 of 132 (18%).

**Origin:** over all random sheets 21 m east-west (−37 to 7) and 48 m too far south (27 to 77). Same as before.

| Type | Random (119) | With the 42 survey sheets (159) |
|---|---|---|
| Wrong cell | 0 | 0 |
| Frame | 0 | 0 |
| Good, 300 m or less | 86 | 114 |
| Fair, 300 to 600 m | 22 | 29 |
| Over 600: whole sheet shifted | 0 | 0 |
| Over 600: part of the sheet | 2 | 2 |
| Over 600: mixed | 9 | 14 |

No bad sheet is a sheet simply moved: on all 16 the points disagree with one another, so no shift would repair them. That is what displaced content looks like, but a wrong match by the operator looks the same, and 6 of the 16 rest on two points. On 13 of the 16 the river check gave no answer. 33 points over 600 m lie on random sheets whose median passes. 407 of the 566 sheets have no score of their own; every sheet is in `score-live-2026-12-21.tsv`.

## Later the same day: the two held sheets
Tuệ, 21 Dec: yes. Plaine des Jarres (E) and Pak-Hin-Boun (E) loaded from run g (moves of at most 12 m and 116 m), read back through the public address and equal to what was sent. **All 566 are now on the site at the paper's positions.** Undo copy: `~/Work/Projects/vma-snapshots/261221-two-held-before/`. The scores above were made before this and not made again.

## The 16 sheets over 600 m, one by one (21 Dec, from saved evidence; no new look at the scans)
Frame: 14 of 16 lie within 14 m of the reference, Cheom Ksan (W) 42 m, Pak-Hin-Boun (E) 114 m (reference probably wrong). Degree lines agree on all 5 double sheets. So none is over 600 m because of its frame. *Patches*: the river patch rule says far off. *Pick*: `pick-three.md`. *Referee*: `click-referee.md` (failed its own marks, so only a hint).

| Group | Sheets |
|---|---|
| Other evidence also says the drawing is off (7) | Poste Deshayes (E), Srépok (W) (patches, pick, referee); Kratié (E), Chamnop (W), and from the survey test Haute Sé Kong (E), Ban Phone (E), Haute-Sé Kong (W) (patches) |
| One click probably wrong (3) | Pha Bo (E), Gia Ray (E), Borikhane (E): the operator later picked the sheet's place, rivers fit within 130 m, referee agrees. Without that click: 309 m on one point, about 660 m, about 1,020 m |
| Only the clicks say so (6) | Ya Li (its far point picked again), Bô - Kham, Pak-Hin-Boun (E), Kon-tum (E) (two points, 611 m); survey test: Ban-Poung (E), Cheom Ksan (W) (two points each) |
