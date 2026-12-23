# 1:25,000 Tonkin: making the corner step work, then a test run of the whole chain (plan, then results)

DEVELOPMENT. Plan written 15 Dec 2026 and committed before any score below was computed. It follows `profile-25k.md`
(the registered test; its T1 failed). Files only: nothing goes to the site, Allmaps or the database.

## What already existed (found before writing anything)

- `corner-finder-v2.md` (9-10 Dec) is a **different** finder from the one T1 tested. T1 tested the 1st edition's U-Net.
  The 9 Dec one is a line finder: outer rule, then 84 px in, then the thin line measured near each corner. It already
  works on this frame: on 30 fresh 1:25k sheets it answered 92 of 120 corners (77%) and Tuệ marked 91 of 92 right, worst
  miss 1.0 px. It failed its own test on coverage alone (bar 80%).
- So the open fault is coverage. 20 of its 28 refusals come from one place: the coarse step found no thick outer rule on
  the left or right of 5 sheets (one of them a double-size scan).
- The catalogue API gives an outline (`bbox`) for all 143 sheets. Saved 15 Dec as
  `work/indochine-25k/catalogue-bbox.json`. On the 16 checked sheets it equals the printed cell on 16 of 16.

## Step 2: the corner step

**Change, one part only.** A new coarse step; the measuring step of the 9 Dec finder (`measure_local`, `corner_estimate`,
parameters `P2`) is used frozen.
1. Outer rule on the 1/4 overview, looked for in three stretches of each side and joined by a line, so a tilted scan does
   not smear it. Scan size is taken from the overview (a double-size scan is read at half size).
2. Neatline = outer rule + a fixed inset. A side with no outer rule (the cut edge of a half-sheet): the thick rules of
   the two other sides stop there, so their end is the neatline; the known frame size is the check.
3. A 480 px window on each rough corner, then the frozen measuring step, starting from the rough lines. No learned part.
4. A corner is refused when a line is missing or the frozen measuring step refuses.

**Split.** The 16 checked sheets by sheet, seed 20261215 (`profile/split.json`): 8 to tune the coarse step, 8 held out.
Frozen by a commit, then the held-out 8 scored once.

**Bars (as T1), on the 32 held-out corners:** answered >= 80%; more than 12 px off <= 2% of the answers, exact 95% bound
reported; median <= 4 px. Pass needs all three.

**Limits fixed now.** Eight held-out sheets is weak evidence: 0 wrong of 32 corners still allows about 9%, and corners of
one sheet are not independent (0 wrong of 8 sheets allows 31%). The measuring step's parameters were set on 9 Dec on all
16 sheets, so for that part the held-out 8 are not clean; only the coarse step is held out.

**Second held-out set, stronger.** The 30 sheets drawn on 9 Dec (seed 20261209, `corner-v2/draw.json`), with Tuệ's
yes/no on 92 corners (10 Dec; plants 9 of 9 caught). The coarse step is not tuned on them and I do not open them before the
freeze; but their refusal reasons were known from the 9 Dec note. Same three bars: coverage on all 120 corners, error on the
92 with an answer. The other 28 have no truth: they are counted as answered or refused, never as right. The measuring step
is the one that made the points Tuệ accepted, so a small median there is partly built in; a big miss is not.

## Step 3: the whole chain (runs only if step 2 answers at least 70% of the held-out corners with at most 1 of them over 12 px)

**Sheets.** (a) the 16 checked sheets; (b) the 30 sheets of the 9 Dec draw: a seeded random sample of the 127 other public
half-sheets, and its tiles are mostly cached. No new draw: this one has corner answers, which a new draw would not.
What is already known about (b): the corners above. Not known: whether any value is read, any cell, any placement.

**Chain.**
1. Corners: step 2, frozen.
2. Values: OCR `corner-km-v1` on the same windows (Colab, the same single session as T2), then a **new parser** (g25-v1,
   development, written on the 8 tuning sheets' texts only): longitude and latitude at the two corners of the printed side, and the tick on
   the cut side ("50'") as a second witness of the longitude.
3. Value rule: the two latitudes differ by 0.125 G and the south one is a multiple of 0.125 G; the longitude is a multiple
   of 0.05 G and needs two agreeing reads (both printed corners, or one and a cut-side tick); any contradiction stops the
   sheet. The half (W or E) comes from which side carries the thick border, not from the catalogue.
4. Cell check, as on the 1st edition: the print must confirm the catalogue outline (within 0.01 G on all four edges).
   Print unread -> a person. Print against the catalogue -> a person.
5. Frame checks, frozen 1st-edition cut-offs: S3 at least 2 corners; S10 opposite sides within 0.45%; S11b shape within 2%
   (pixel aspect 1.0055); S14 scale within 2% of the run's median.
6. Place: corners to the grade box, degrees, affine (2 corners: similarity), shift 514 E / -27 N (480 / -26 also written).

**What is reported:** per sheet placed or refused, the first reason, the values read. How many the print alone would fix
without the catalogue. Frame shape and scale. Cell against the catalogue. W/E halves and neighbours: their shared corners
(this agreement is nearly automatic once both cells are right, because each corner is tied to its printed value; it can
only show a wrong cell). None of this is accuracy on the ground.
On the 10 sheets of (a) with Tuệ's blind points (8 Dec), the chain's placement is scored on those points under both
shifts, next to the same score from the checked corners. Those points were used before, so this is development.

**Planted errors** (counted per sheet, exact one-sided 95% bounds; run on the sheets the chain places):
moved cell (the catalogue says each of the 8 neighbour cells); halves exchanged (the catalogue gives the other half's cell);
one printed value replaced by its next 0.05 or 0.125 G step before the value rule; one corner moved by 30 and by 50 px in 8
directions, each corner in turn. A plant passes when the sheet is still placed.

**Tiles:** at most 1,200 requests, R2 tile host only, counted from the fetcher's log.

## Results

### Step 2, tuning half (8 sheets, DEVELOPMENT)

First version: 23 of 32 corners answered. It took the scale bar under four W halves for the frame's bottom rule. One change:
the top and bottom rules are now the outermost pair whose distance fits the frame height within 2%. After it: 31 of 32
answered, none over 12 px, median 0.8 px, worst 1.9 px. Nothing else was changed. The rough corner alone (no measuring) is
within 6.5 px on all 32. Before this freeze I counted the tiles the other sheets would need; that count showed that the
coarse step finds a rough line for every held-out sheet and misses 2 corners of the 30. Nothing was changed for it.
**Frozen at this commit**; the held-out half and the 30 sheets are scored once after it.

### Step 2, scored once after the freeze: **PASS on all three bars, both sets**

| Set | answered | over 12 px | by sheet | median | worst |
|---|---|---|---|---|---|
| Held-out, 8 sheets | 31 of 32 (97%) | 0 of 31 (bound 9.2%) | 0 of 8 (bound 31%) | 0.87 px | 1.75 px |
| 9 Dec draw, 30 sheets | 118 of 120 (98%) | 0 of 90 with a truth (bound 3.3%) | 0 of 25 (bound 11.3%) | 0.04 px | 0.88 px |

Eight sheets is weak evidence. On the second set the median is partly built in: Tuệ's "yes" answers of 10 Dec were given to
points from the same measuring step. 28 answered corners there have no truth. The step 3 gate is met.

### Step 3, the value rule and the pass marks (written 15 Dec, before any held-out or drawn sheet was scored)

Parser and rule: `scripts/indochine25k/values_25k.py`, g25-v1, frozen at this commit. It was written on the 8 tuning sheets'
texts. There it accepts 5 of 8 sheets, none wrong; the 3 stops are latitudes the OCR did not return.
- A label is bare digits: the "G" comes out as a 9 or is lost. 3 is often read as 5, so a fraction 575 (on no sheet line) is
  read as 375, and 25 G (outside the series) as 23 G. Values outside the series' extent are dropped; the extent comes from
  the catalogue, so the parser is not fully independent of it.
- The cut-side tick often loses its minute mark ("10" for 10'), so a bare "10", "20" ... in a cut-side window counts as a tick
  that can confirm. Only a tick with its mark can contradict. This is looser than the plan's wording ("50'").
- **What I had seen:** after the registered T2 I printed the first texts of all 64 registered windows, the held-out sheets'
  among them. Those are other crops of the same corners. So the 8 held-out sheets are not a clean test of the parser. The 30
  drawn sheets are: none of their texts had been looked at.

Marks, held-out and drawn sheets apart, scored once:
- **V1 values:** 0 wrong among accepted sheets. Truth: the cards for the held-out sheets. The drawn sheets have no cards, so
  every accepted sheet that differs from the catalogue is looked at, and agreement with the catalogue counts as right.
- **V2 coverage:** at least 50% of the sheets get a value.
- **V3 plants** (all placed sheets): no moved cell, no exchanged halves and no moved value is placed; a corner moved 50 px is
  stopped in at least 95%. 30 px is reported with no mark.
- The chain passes if all three hold on the drawn sheets. Ground error is development only (Tuệ's points were used before).

### Step 3, scored once (15 Dec, run `work/placement/runs/tonkin-25k/2026-12-15-first`): **FAIL on coverage, by one sheet**

| Mark | Drawn, 30 sheets (the clean test) | Held-out, 8 sheets (texts partly seen) |
|---|---|---|
| V1 wrong values among accepted | 0 of 14 (bound 19%): pass | 0 of 3 (bound 63%): pass, says little |
| V2 sheets with a value, at least 50% | **14 of 30 (47%): FAIL**, 15 needed | **3 of 8 (38%): FAIL** |
| V3 moved cell / halves exchanged / moved value placed | 0 of 112 / 0 of 14 / 0 of 104: pass | 0 of 24 / 0 of 3 / 0 of 24: pass |
| V3 corner moved 50 px (30 px, no mark) | 448 of 448 stopped (448 of 448) | 96 of 96 (96 of 96) |

By sheet, the plant bounds are only 19% (0 of 14) and 63% (0 of 3). With the 5 tuning sheets, 22 of 46 sheets are placed
and 24 go to a person. All 24 stop at the value reader; none stops at the corners or the frame checks.

**V1 on the drawn sheets is weaker than it looks.** Their truth is the catalogue, and the chain also refuses any print that
differs from the catalogue. No accepted value differed, so the cell check refused nothing.

**Why the 16 drawn sheets stop.** 13: a latitude was not read at one or both corners. The images show why: the latitude is
printed sideways, and the OCR often misses it, while it reads the level longitude. 1 (Cua Tra Ly): not a half-sheet, rightly
sent to a person. 1 (Hiep Hoa (E)): the print says 23G,75, the OCR gave "23575", and the parser's 5-for-3 rule turned that
into 23.375. This is a wrong value made by the parser; the rule stopped it because the latitudes were not one sheet apart.
1 (Ke Sat (E)): the values were right, but the tick 30' was read as 50', a false stop.

**One plant kind does get through, on a tuning sheet.** Phu Tu Son (E) 1911 has three corners, so the opposite-sides check
cannot run: 16 of its 24 corners moved by 50 px, and 21 of 24 moved by 30 px, are still placed. A three-corner sheet should
go to a person; not changed here.

**Looked at:** one corner each of 4 placed and 8 refused drawn sheets. On all 12 the cross sits on the inner neatline
corner, and on the 4 placed the printed values match the ones read.

**Agreement.** Among placed sheets, 3 pairs of halves and 2 north-south neighbours share the right edge. One overlap is
the same sheet in two editions (Phu Tu Son (E) 1911 and 1925), not an error. Frame shape is within 1.1%, scale within 0.3%.

**Ground (DEVELOPMENT, 5 sheets, points used before).** Per-sheet median error, middle of the five: 66 m with 480 E / -26 N,
65 m with 514 E / -27 N; from the checked corners 64 and 63 m. The chain is within 4 m of the checked corners on every sheet.
It cannot choose between the shifts. Hoai Duc Phu (E) is about 900 m off under both, as it was on 8 Dec (3 points), and the
chain places it with no warning: right corners and right values do not show this.

**Not shown:** ground accuracy on fresh sheets, and anything about the other 97 of the 143 sheets.

**What carried over:** unchanged, the line measuring step, the OCR, the frame checks, the runner, the tile fetcher.
Changed for this series: the rough corner step (thick border), the value parser and rule, the cell in grades, the routing file.
Not usable: the 1st-edition corner model.

**Tiles.** 172 requests in the log (126 tiles, 46 info files), all to the R2 host; about 10 more in early tuning. Step 3 made none.

**Other series.** No shared file was changed. `vma-place verify --all --series indochine-100k-1st` passes. The 2nd edition
**cannot be verified now**: `scripts/placement/flag2_561.py` reads `margin-all.json` from an old session's scratch folder in
/private/tmp, and that folder is gone. The copy of the script in `release/placement-v1` reads the same path.

**Next:** turn the latitude label upright in a tight crop at the known corner and read that. It targets 13 of the 16 stops and
needs one short Colab run. All 46 sheets are now used, so it must be scored on sheets from the other 97 (new tiles: ask).

## Step 4: read the sideways latitude upright (written 15 Dec, before any fresh sheet was fetched or read)

Tuệ said yes to this step on 15 Dec. All 46 sheets used so far are development.

**Reader g25-v2, frozen at this commit** (`labels_25k.py`, `values2_25k.py`):
- Crop the latitude label at the corner the corner step found, turn it upright, read it in four views (two cuts, two sizes)
  with the same OCR models. No extra tiles: the crop comes from the corner window.
- A latitude read is firm when the mark between grade and fraction is seen (the G, or the 9 it turns into) or when only two
  fraction digits follow. Two views must agree and no firm read of that corner may differ.
- Bare digits are weak, because they can mean two things: "23575" is 23G,75 with the G read as 5, or 23G,37'5. A weak corner
  never stands alone: it counts only when the other corner is firm and one of its meanings is exactly one sheet away. The
  5-for-3 rule that made 23.375 out of 23G,75 is gone. With the G or 9 seen, a fraction 575 is still read as 375.
- Longitude, ticks and the sheet rule are g25-v1, unchanged.
- **Three corners: to a person.** S3 now needs four corners (route-25k 0.2.0, this series only). Stricter than before.

**Development result (46 used sheets, catalogue as truth):** 88 printed corners, 0 wrong firm latitudes; 36 sheets get values (was 22),
33 are placed. No plant is placed (moved cell 264, halves 33, moved value 248, corner 30 px 1,056, corner 50 px 1,056).
These numbers are tuned and prove nothing about new sheets.

**Sample.** `profile/draw-fresh2.json`: the 143 sheets minus the 46 used leave 97; seed 20261216, first 30 after a shuffle. No
replacements: a sheet that cannot be fetched counts as not placed. The draw has some sheets whose other half, or other edition,
was used in development, so it is fresh by sheet, not by place.

**Run.** Overviews and corner windows from the tile host only, hard stop at 1,900 requests; expected about 1,200. Colab, same
open T4 session as the development job. Corner step frozen as in step 2. Then one run, one score.

**Truth.** The catalogue outline, which the chain also checks against, so agreement there is partly built in. As a second
truth, I (Claude) read both labels of every printed corner from pictures, shuffled and numbered without names, and save the readings
in `profile/blindread-fresh2.txt` **before** any machine value or catalogue outline of these sheets is opened. This is one
machine reader checking another, not a person; it is still independent of the catalogue and of the OCR.

**Marks, scored once:**
- **M1** 0 wrong values among the sheets given a value, against the readings by eye; where those are missing, the catalogue.
- **M2** at least 50% of the 30 sheets placed (15).
- **M3** plants on all placed sheets: no moved cell, exchanged half or moved value is placed; a corner moved 50 px is stopped in
  at least 95%. 30 px is reported.
- The step passes if all three hold. No ground test: there are no blind ground points on these sheets.

### Step 4, scored once (15 Dec, run `work/placement/runs/tonkin-25k/2026-12-15-fresh2`): **PASS on all three marks**

| Mark | Result on the 30 fresh sheets |
|---|---|
| M1 no wrong value | **0 wrong on 23 sheets given a value (one-sided 95% bound 12%): pass** |
| M2 at least 15 placed | **21 placed (70%): pass** |
| M3 plants | moved cell 0 of 168, halves 0 of 21, moved value 0 of 166 placed; corner 50 px 672 of 672 stopped (30 px 672 of 672): **pass** |

By sheet the plant bound is 0 of 21, at most 13%.

**Truth.** I read both labels at 57 corners by eye and committed the readings (40cfc772) before opening any machine value. All 23
sheets with a value were covered at both printed corners. The 114 readings also agree with the catalogue, every one. So
the truth no longer rests on the catalogue alone. It is still one machine reader (Claude), with no person behind it.

**One wrong corner value, stopped.** Sen Cu (E), south-east: three views read 22.125, the fourth lost a digit ("2225") and gave
22.25. The reads disagreed, so the sheet went to a person. A read with only two fraction digits counts as firm; if two views
lost the same digit, it would be a wrong firm read, and the one-sheet-apart rule and the catalogue would have to stop it.

**The 9 refused.** 6 lack a corner: five miss one printed or cut corner (faint or rough line), and Kien An (W) misses all four,
because its scan is 1.3 times the usual size and the rough step only knows whole factors. Of these six, Ha Chau (W) and
Cho Ganh (W) had all values read and were stopped by the new four-corner rule alone. 2 stop at the latitude: Sen Cu (E) above,
and Phu Nghia Hung (E), where a trailing mark was read as a digit. 1, Thuy Anh, is not a half-sheet, rightly sent to a person.

**Corner step on these sheets:** 111 of 120 corners answered (93%; 98% on the 9 Dec draw). No checked truth exists for them. I looked at all
84 corners of the placed sheets: every cross sits on the inner neatline corner, as far as a 75 px picture shows.

**Agreement.** Three pairs of halves and three other neighbour pairs share the right edge. The one overlap is the same sheet in two editions
(Vinh Yen (W) 1906 and 1919). Frame shape within 0.9%, opposite sides within 0.3%.

**Not shown:** ground accuracy on any fresh sheet. Right corners and right values do not exclude a drawing that is off
(Hoai Duc Phu (E) 1911 is about 900 m off with both right).

**Cost.** 1,193 requests, all to the tile host (1,163 tiles, 30 info files). One free Colab T4 session, about 45 minutes, stopped.
`vma-place verify --all` passes after the change (both 1:100,000 editions and the corpus); no shared file was changed.

**Next:** a blind ground test of placed fresh sheets. It needs a person's clicks, so it waits for Tuệ. Smaller: let the rough step
take any scan size.

**Added later the same day (`match-25k.md`):** matching to today's water and slopes finds no misplaced sheet among the 21, and it suggests that Hoai Duc Phu (E) 1911 is in place and that two of its three clicks of 8 December are wrong.
