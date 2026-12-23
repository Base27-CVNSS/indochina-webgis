# Improvements to placement and check (22 December 2026)

**Question.** Where do the placement and the automatic check fall short, and what is worth fixing first?
**Answer.** Eight items, in one order. The check becomes a measurement tested without clicks, and its readings feed back into placement. Placement gets per-series frames and readers (L7014 round 2) and a tighter title rule.
**So what.** Bet 2 (measured gates): people are needed only where both modules fail. Clicks become a fallback with known noise, not the yardstick.

## Where each module fails now

| Module | Fails where | Evidence |
|---|---|---|
| Placement: frame | new series, double frames | L7014: 21 of 35 referrals "corner not found"; French rough network 1 of 60 |
| Placement: readers | new print | French grade/tick/km readers cannot read L7014; Roman numerals misread 6 of 60 |
| Placement: decision | W/E halves | the title cannot tell the halves apart; all 11 planted wrong cells accepted came through it (11 of 305 double) |
| Placement: fit | the content, not the frame | frame about 10 m; content over 600 m on a group of sheets; one shift for the series only |
| Check: yardstick | scored against clicks only | clicks hold matching error (13 of 34 far points own mistakes) |
| Check: output | sorts, does not measure | three labels; direction, spread, interval dropped |
| Check: readings | flat ground, moving rivers, thin data | 3 false flags from relief on flat land; no Thai data |
| Check: use | once, on 15 Dec positions; not in the run; not fed back | 9 cleared sheets moved 100–276 m since |

## The eight, in order

| # | Module | Change | Smallest test | Kill result |
|---|---|---|---|---|
| 1 | Placement | Title vouches for the sheet, not the half: a half needs the margin or neighbours | replay the planted test on the 533 | correct placements lost exceed accepted wrong cells removed |
| 2 | Check | A measurement: per-sheet error, direction and interval from supported readings; "not measurable" when evidence is thin. Flat relief squares skipped, matches weighted by sharpness, large mobile rivers dropped | rule fixed first; all placed sheets | fewer than half the sheets measurable |
| 3 | Check | Tests without clicks: planted shifts 300/600/1000 m on about 40 sheets; rivers v relief where both; leave one square out | as stated | planted shifts not recovered within 150 m on most sheets, or rivers and relief disagree more than they agree |
| 4 | Both | Check as a stage of the run, on the run's own positions | one run | changes any placement decision (it must not) |
| 5 | Placement | Per-series frame and readers from free labels (GeoPDF, placed sheets) | L7014 round 2, fresh 60 (running) | coverage no better than 25 of 60, or any mark failed |
| 6 | Check | Third witness: place names read on the map matched to a gazetteer (GeoNames / NGA GNS) | 20 sheets, names v rivers/relief | names agree with neither |
| 7 | Placement | Correction from the check: one shift per sheet where its readings agree, scored on held-out readings; frame and corrected position both reported | the 1945–50 photo group | held-out error not reduced by 20%, or worse away from water |
| 8 | Both | Order of work from the margin source notes (all 580 read): sheets from 1945–50 photographs checked first | count the flagged among them | no gain over random order |

Longer term, not now: a frame finder needing no training (lines plus the known cell shape), networks only as fallback; readers as a general OCR plus a list of the labels a series can print.

## Paper

Item 2 with 3 replaces clicks as the main error measure; clicks remain for sheets the measure cannot reach, reported with their noise (61 m repeats; wrong-feature rate). Item 1 changes the planted result in 5.2. Item 7 is future work unless it passes. Section 5 order: placement, then the check (automatic, then by hand).

## Cost

Items 1, 4, 8: minutes. Items 2–3: about 1–2 hours on the laptop from saved tiles, 2 workers beside the L7014 training. Item 6: half a day, gazetteer download (free) needs a yes. Item 7: half a day after 2–3.

## Result, item 1 (22 Dec): KILLED as written

Rule tried: the title alone never backs a cell; it counts only beside the catalogue. Replayed from the saved answers of the trial run (`all-581-trial`), planted test unchanged (scratch copy `score/planted_title.py`, 77 s).

- Planted wrong cells taken: 11 sheets (14 cells) before, **0 after**.
- Correct placements lost: **14** of 533, all first edition (13 double, 1 odd): Ya Li, Phu-Gia, Cua-Sot, Ban-Poung, Tuy-Hoa, Paksé, Poulo-Gambir, Ha-Lang, Savannakhet, Keng-Kabao, Qui-Nhon, Bô-Kham, Van Trinh, Hon-Vat.
- Kill line: lost (14) exceeds removed (11). Not adopted.

What it shows: these 14 first-edition sheets have no catalogue cell to weigh, and rest on the margin plus the title. The title cannot tell neighbouring cells apart where a sheet's area overlaps them, so a misread margin on these sheets would be accepted. For the paper: say that 14 sheets rest on the margin and the title alone, and that the 11 planted acceptances all come from them.
