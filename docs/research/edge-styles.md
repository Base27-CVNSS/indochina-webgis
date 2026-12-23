# Edge styles of the Indochina 1:100,000, both editions (rule, 19 Dec 2026, written before any image was opened)

**Question.** How many frame styles does each edition have, and do they line up with where the corner finders fail?
**Method.** 40 sheets per edition, `random.Random(20261219).sample` of the sorted sheet ids (2nd: 348, 1st: 218). Look at the
four cached 600 px corner windows of each, shown at half size. Name each style from what is on the paper (lines, widths,
graduation band, label boxes), and note blank corners separately. One reader (Claude), not blind to edition. Exploratory,
not a test. Join to the outcomes of run `2026-12-18-clean-c` only after every sheet is labelled.
**Kill.** Styles blur into each other, or do not line up with where the finders fail.

## Result (19 Dec, exploratory)
Labels for the 80 drawn sheets: `edge-styles-labels.json` (saved before any outcome was read).

| Family | What is on the paper | 2nd (of 40) | 1st (of 40) |
|---|---|---|---|
| **Graduated** | thin map edge, corner boxes with km values (K), graduation band, thick outer line | 16 (12 plain K, 2 with km grid, 2 with red "kms") | 40 (39 with arrow corner labels, 1 as in the 2nd edition) |
| **Plain, thick with thin lines** | thin map edge, wide blank margin with degree labels, thick line with thin companions | 10 | 0 |
| **Plain, one thick line** | the same with a single thick line | 14 | 0 |

- Blank corners (under 3% ink or colour just inside; rough machine count): 2nd 7 of 160, 1st 29 of 160.
- Run `2026-12-18-clean-c`, drawn 2nd-edition sheets: graduated 9 of 16 placed, 3 with a declined corner; plain 20 of 24, 0 declined.
- **Added after seeing that:** all 41 2nd-edition sheets with a declined corner (S3) labelled: **37 graduated** (29 plain K, 3 red "kms",
  5 other reprint layouts), **4 plain**. The random draw puts graduated at 16 of 40 (40%) of the edition.

**Reading.** The corner finder's weak case in the 2nd edition is the graduated frame, which is also the whole 1st edition's frame. The
split that matters for corners looks like frame family, not edition. Why the line finder fails there is not tested (likely: many
parallel lines, and grid or graticule lines crossing the corner). One reader, not blind to edition. The kill did not fire.
**Next, not run:** the 1st-edition U-Net on those 37 sheets' cached windows, rule written first.

## Sorting all sheets, single or double edge (rule, 19 Dec, written before the script ran)
Tuệ's split: **double** = the graduated frame above, **single** = either plain frame. Script `scripts/placement/edge_type.py`;
per side of each corner window, count the lines 25-130 px outward from the corner; a sheet is double when more than 4 of its
8 sides hold a line, single when fewer, unsure at 4. Cut-offs set from the look above, not from any script output.
**Test:** 20 sheets per edition never labelled (seed 20261220), labelled by eye without seeing the script's answer.
**Pass:** at least 95% of them right (38 of 40). Unsure counts as wrong. No retuning on these.

**Result (19 Dec, one run): PASS, 39 of 40** (the miss is a 2nd-edition double sheet the script calls unsure). All 566 sheets:

| Edition | Single | Double | Unsure |
|---|---|---|---|
| 2nd (348) | 224 | 116 | 8 |
| 1st (218) | 1 | 217 | 0 |

2nd edition in run `2026-12-18-clean-c`: single 201 of 224 placed (90%), 5 with a declined corner; double 61 of 116 placed (53%),
35 declined; unsure 4 of 8 placed, 1 declined. On the 118 other sheets labelled earlier (seen while setting the rule) it agrees on 115.
Cached windows only; no requests. The 14 records outside the run have no windows and are not sorted. Output (git-ignored):
`work/indochine-100k/edge-type.json`. The script's 2nd-edition windows come from the main checkout's cache.

**The 8 unsure sheets (20 Dec, by eye):** single Gia Ray (W), Kratié (E), Ron (W), Qui Nhon (W); double Phu Diên Châu (E),
Sam-Neua (E), Savannakhet, Vang Vieng (W). In the four double ones the cached windows are off the map corner (cut at an early
starting guess), so the script saw lines on only some sides. Savannakhet, placed in `clean-c`: its four final corners, drawn on
the local scan, sit on the map corners. The sorter's input, not the run, was at fault there.

## Provisional and odd sheets (20 Dec, all 566 looked at once, one reader)
**Provisional**, two marks that never fall on the same sheet (`work/indochine-100k/provisoire.json`): the small title line "Édition /
Rédaction Provisoire" (macOS text reader on the top 12%: 128 2nd, 2 1st; misses possible, so a lower bound) and the blue stamp
"PUBLICATION PROVISOIRE" (by eye on the bottom margins: 16, all 2nd). So 144 of 348 2nd-edition sheets: common, not odd.
**Odd layout** (`odd-sheets.json`, thumbnails, not exhaustive): no outer frame, half-size or landscape sheet, stepped or tabbed
frame, red-only proof, another series' layout. 16 sheets; a 17th, `130371ca` (1st edition, no frame on its left side), came from the line count on the run's own windows, later the same day.

## A written rule for odd (20 Dec, written before the labels below were made)
The list of 16 odd sheets mixed two things: an unusual **size** (double-wide, long, half) and an unusual **edge**. From here the type is the
edge alone; size is a separate field and changes no type.
- **By eye.** Single: the same plain edge on all sides, one line, or one thick line (with thin companions) beyond a wide blank margin. Double: a graduated band
  between a thin inner line and a thick outer line, on all sides. Odd: the sides are not of one kind, or an edge is missing, broken or stepped.
- **By the module.** Eight places are looked at, two at each corner, 25 to 130 px outside the map. A line at 2 places or fewer: single. At 6 or more: double.
  At 3 to 5: odd. No list. It sees no name, edition, size or outcome. These cut-offs were set after seeing the counts for all sheets (nearly
  all singles have 0 and doubles 6 to 8), but before any label below.
- **Test.** 40 sheets drawn at random (seed 20261222) from all 566, shuffled with the 17 sheets now called odd and every sheet with 3 to 5 places.
  Claude labels them from the four corner windows, numbered, with no name and no count shown; labels are saved before the comparison.
- **Pass:** 38 of the random 40 right. The odd ones are reported as counts; they are too few for a rate, and have been seen before. One reader, the same who wrote the rule.
- **Size.** Width over height of the rough frame within 0.05 of 0.745: usual; else other.

**Result (20 Dec).** 59 sheets labelled (`work/placement/inputs/type-labels.json`, saved before the comparison).
- **Random 40: 40 right. PASS**, with one change to the definition made on seeing the pictures and before comparing: many half sheets have no frame on one side by
  design. By the text above they would be odd; they were labelled double, "open left" or "open right".
- Odd: of 6 sheets labelled odd the count found 3; it called 2 ordinary sheets odd.

**Definition changed after that (Tuệ, same day).** Double is anything framelike between the map and the outer line, with or without bars: Haut-Donnaï and
Ron (W), which have km values and an inner frame but no band, are double. Odd is kept for sheets with no usable frame.
**Rule now:** odd when neither left nor right has an outer line and fewer than 6 of the 8 places hold one; else double when 3 or more places hold a line, one of them
above or below the map; else single. It was fitted on sheets already seen, so this is no test: it gives all five types Tuệ had changed by then and moves no other sheet.
Tuệ's check: blind, 104 sheets, below. The outcome counts below come from the modules (429 placed).

**The 17 sheets once called odd, seen whole:** 5 whole sheets, twice as wide; 5 stepped or with the map through the frame; 2 variants of double; 2 ordinary doubles; 2 without a
usable frame; 1 whose map runs up to the outer line. Looking along the sides then showed five more broken frames: `85967c9c`, `e60aef9c`, `75554cca`, `a2104ba5`, `49717028`.

**Leads, not tests.** Placed, by label: single plain 202 of 226; double plain, 2nd edition, 63 of 115; double open, 1st edition, 157 of 188; double plain, 1st edition, 3 of 22.
So an open side does not go with failure; the few 1st-edition sheets framed all round do. Double sheets of square or whole size: 0 of 10.

## The blind check of the edge type (20 Dec, written before the first answer)
All 566 at once, labels in view, was too much and not blind. Now: one sheet at a time, single, double, odd or unsure, with no label, name or part shown.
- **Doubtful, 44:** lines at 1 to 5 of the 8 places, odd, no rectangle, or a side not seen, half there or broken. This list was made after Tuệ's 5 changes on the old page, and all 5 are in it.
- **Random, 60** of the other 522, seed 20261220. Only these give a rate.
- **Report:** differences in each part; for the random part the upper 95% limit on the share wrong (0 of 60 gives 4.9%). Unsure is counted apart.
- **Rule:** no difference in the random part: the labels stand, with Tuệ's answers on the doubtful ones. One or more: look at what those sheets share, and check that kind next.
- Layout is not checked by it, except where a side looks broken; size is measured and is tested against the print.

**Result (20 Dec, 104 answered in 2 minutes, none unsure).** Random: **60 of 60 the same**, so at most 4.9% of the 522 clear sheets are wrong (95%). Doubtful: 41 of 44 the same.
The three that differ, all now **odd**, have a frame drawn unlike either design, with no graduated band: `d1704060` (map runs up to the thick line; was single), `a5e4cf58` and `08d92d98`
(two thin lines close round the map, km values but no corner box; were double). So odd now means: no usable frame, or a frame unlike the two designs. On the old page, labels in view, Tuệ had called `a5e4cf58` double; the blind answer stands.
By the rule above the other labels stand. **Totals: single 228, double 333, odd 5.** Answers: `work/placement/inputs/edge-checked.json`. The module's own labels are unchanged (229, 335, 2).

## Scale (21 Dec, added after the fact)
Missing from this look and found only after a failed test (`auto-match.md`): every sheet is 1:100,000, so a placed frame gives metres per scan pixel. On the 517 placed: 490 at 8.47 m (within 1%), 21 at about 8.2, 6 at about 14.3; single and double alike; pixels square within 1%. Now a witness in the pipeline: `scale-witness.md`.
