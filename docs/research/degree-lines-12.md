# The 12 sheets left, placed by their printed degree lines (rule, 21 Dec 2026, before any fit)

Tuệ, 21 Dec: "first i want to completely place all sheet". Run f leaves 12 (`docs/paper-placement/journal/supplement.md`, Table S11).

**What was seen first** (scans, saved half-size): all 12 print meridians and parallels every 0.20 grade, or ticks for them, with the numbers in the margin. The pipeline reads these numbers for the cell only, never as positions. A line needs no corner, no closed frame and no km box.

**Method** (`scripts/placement/degree_lines.py`).
1. Claude reads, on the saved scan, where some numbered lines meet the margin (sheet, number, pixel). At least two meridians and one parallel, or the reverse. These give a rough place only (shift, turn, one scale).
2. The program follows every 0.20-grade line that the rough place predicts, inside the map: every 30 px it takes the darkest thin line within reach of the prediction. An affine map from pixels to the survey's km is fitted to all of them, with far points weighted out, and the reach is narrowed twice (25, 12, 6 px at half size).
3. Luân Châu prints ticks and crosses, not lines: its read marks are the points, and it is reported apart.

**A fit is accepted** if all hold:
- at least 2 meridians and 2 parallels were followed, each on at least 8 places;
- each line left out in turn is predicted by the others within **100 m** (median over its places); with only 2 of a kind, leaving one out says nothing of the scale, so the scale must then come from the scan group;
- a full-size pixel covers the same ground across and down within 1%, and lies within 1% of a scan group of run f (`scan-groups.json`).

**The number check, apart from the lines.** The km printed at the corners are not used in the fit. The fit's km at those corners are compared with the print: within 0.3 km agrees. A disagreement is reported, not hidden, and the sheet is looked at before anything is claimed.

**Controls, first.** 10 sheets placed by run f with a double edge and their scan saved, 5 per edition, seed 20261221. The rough place is the run's, spoiled by a random shift of up to 400 m and turn of up to 0.3 degrees. At the run's four corners the fit must lie within **150 m** (largest corner). **Pass: at least 9 of 10 accepted and right, none accepted and wrong.** Fail: the method is not used on the 12.

**Then a look.** Each accepted sheet is shown to Tuệ on the two-map page with traps, as in `look-12.md`. Until then it is a *proposal*, not a placement. Counted after that as **placed with help**, by a new kind of help (numbers read by an AI assistant), never as part of the 523.

**What it cannot show.** Claude read the numbers and wrote the rule after seeing the 12 scans. The lines carry the survey's own origin, like the frame. Nothing here is about displaced content.

## Controls, first set (21 Dec): FAIL as written
8 of 10 right (worst corner 29 to 105 m), 1 declined (Huong Khé (E), one meridian only), **1 accepted and wrong** (An -Châu (W), corners up to 663 m off). Looked at: the run is right there. For a third of its length the program followed the side of the frame, which runs about 410 m beside the 116.20 meridian. The true lines lie within about 70 m of the run.

## Second set (rule, before it runs)
One change: a place within 7 px of a side of the frame is not taken as a degree line. Nothing else moves. Ten **new** sheets, 5 per edition, seed 20261222, the first ten left out. A sheet with fewer than 2 meridians or 2 parallels is declined by the rule and says nothing about accuracy, so the marks are: **none accepted and wrong** (over 150 m at any corner), and **at least 8 of 10 accepted and right**. If it fails, the method stops here.

### Second set: result (21 Dec): PASS
9 of 10 right (worst corner 26 to 137 m), **0 accepted and wrong**, 1 declined (Muong Phine (W), one meridian). The method is used on the 12; what Claude read is in `scripts/placement/degree_lines_left.py`, committed before the fits.

## The 12 (21 Dec): 10 accepted by the rule, Luân Châu from its ticks, Thakhek misses it by 7 m
After the first try the rough place took its turn from the frame's top edge (the margin marks alone sit on two sides and leave the turn loose), and more of Vientiane Ban Keun's labels were added. The accepting rule did not move.

| Sheet | Largest miss of a line left out | Off the printed km at the corners | What had stopped it |
|---|---|---|---|
| Kralanh (W) 1st | 9 m | 60 m | misfiled one column pair; the look could not tell |
| Ban Sot (E) 1st | 74 m | 70 m | no frame line found |
| Quang Ngai 1st | two lines a kind | 30 m | its west side is the 118 meridian, so the frame is not a rectangle |
| Kompong Thom (W) 1st | 20 m | 50 m | the frame steps out at the lower left |
| Bac-Kan (W) 2nd | 17 m | 40 m | ticks and km box objected |
| Than-Poun (W) 2nd | two lines a kind | 70 m | ticks and km objected |
| Cao-Bang (W) 1st | two lines a kind | 30 m at the south; **3.0 km at the north** | prints 650, the lines say 653.0: the sheet is 53 km tall |
| Cao-Bang (E) 1st | two lines a kind | under 10 m at the south; **3.05 km at the north** | as its other half |
| Ron (W) 1st | 16 m | prints none | the map runs 15 km past the frame |
| Vientiane Ban Keun 1st | 61 m | prints none | 63 by 83 km, on no cell |
| Luân Châu 2nd | six ticks, worst 7 m off the rough fit | prints none; corners within 75 m of its cell | one corner not found |
| **Thakhek 1st** | **107 m** (limit 100) | 20 m at NE and SE; **15 km at the west** | prints 112.5, the lines say 127.5: the sheet is 52.5 km wide |

So on Cao-Bang and Thakhek one printed corner number is wrong for the map's edge, and that is why the size check stopped them. Thakhek is **not accepted** under the rule as written; it is shown in the look all the same, and stays marked.

**Look** (`degree_look.py`, seed 20261223): 12 sheets and 8 traps from sheets not asked before. Rule of `look-12.md`, second sitting: no trap called the same. Five sheets are beside today's relief, a weaker test (the traps have to have map beside them).

### Look: result (21 Dec): the sitting counts
None of 8 traps called the same. **10 of 12 "same"**: Vientiane Ban Keun, Quang Ngai, Cao-Bang (W) and (E), Thakhek, Bac-Kan (W), Kralanh (W), Luân Châu, Ban Sot (E), Kompong Thom (W). These are placed with help; Thakhek stays marked as outside the fit rule by 7 m. Ron (W): can't tell. Than-Poun (W): different.

### Asked again: Ron (W) and Than-Poun (W) (rule before the clicks)
By the rule a "different" is looked into. Than-Poun (W) is four fifths blank paper and was shown beside bare relief; Ron (W) was shown beside relief too, since the run's own placed sheets hold no copy of it. Claude drew Than-Poun (W) with its placed neighbours: the lines run on across every side. That is Claude's reading and does not count.
**The page** (`degree_join.py`, seed 20261224): two sheets joined at one edge, 9 km of each. Do roads, rivers and hills go on? The 2 sheets, 3 true joints of placed sheets, 6 false ones (the sheet one cell further along).
**Rule:** the sitting counts if no false joint gets a yes and at least 2 of the 3 true ones do. Yes: placed with help. No or can't tell: the sheet stays with a person, and is not asked a third time. This is a second question on the same two sheets, with better pictures, and the paper has to say so.

### Asked again: result (21 Dec): the sitting counts, both yes
None of 6 false joints got a yes (5 no, 1 can't tell); 3 of 3 true ones did. Than-Poun (W) and Ron (W): **yes**. So all 12 are placed with help, and **566 of 566 records have a position: 523 with no person, 43 with help**.

**Against the older reference** (8 of the 12 have one): 4 within 100 m (Kompong Thom (W) 41, Than-Poun (W) 45, Bac-Kan (W) 45, Luân Châu 75). Over: Cao-Bang (W) 3.0 km and (E) 3.0 km (the reference took the printed 650); Ron (W) 1.1 km (its reference SW corner alone is off, the other three agree within 110 m); Ban Sot (E) 356 m (its reference SW corner is 0.43 km from the lines, SE 0.13 km). The reference is not corrected: Claude knew the answer when looking.
Exceptions to the rule that stay marked: Thakhek (107 m, limit 100) and Luân Châu (six ticks, no lines). Than-Poun (W) and Ron (W) were asked twice.
Positions: `work/placement/answers/degree-lines/left.json`; frames cut to km in `results_numbers.py`; list in `with-help.tsv` of run f.
