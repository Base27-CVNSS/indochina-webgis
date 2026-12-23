# Three fix tests on the clean run's failures: rules, written before any number (18 Dec 2026)

Tuệ, 18 Dec: "try all" (the three fix candidates in `clean-b-failures-2026-12-18.md`). Run: `2026-12-17-clean-b`. Saved files only; no model run, no tile request.

## What is measured
Every 2nd-edition sheet has a **would-be placement**: the control points of `grid-trial-561-refined.json`, which exist for sheets sent to a person too. For a sheet that `corpus-o` also placed, **D** = the largest ground displacement between the would-be placement and the `corpus-o` placement, at the same pixel control points (the method of the deviation check, affine fit of each, evaluated at the union of both runs' points). **Right** = D <= 100 m. **Wrong** = D > 100 m. Sheets `corpus-o` did not place have no comparator; they are counted, not scored.
The reference is the operator-checked placement, not the truth; a "wrong" here means "disagrees with the reference by more than 100 m".

## No tuning
No cut-off is chosen on these sheets. Each change below is a **binary switch defined by the category** (a signal that already exists), not a fitted number. The sheets cannot also serve as a held-out set, so the result is **descriptive for this corpus and is not a validated rule**. A rule that would go into a run needs a different set (the 1:25k sheets or a second series) and is written separately.

## Test B: tick check S20, split by cause
Switch: **"too few ticks" alone no longer stops a sheet** ("outside" still does). Population: 2nd-edition sheets whose only hard signal is `S20 too few ticks`.
Report: n, n with a reference, how many right/wrong, the count it would add and the wrong ones among them. Also the other side: of the sheets with `S20 outside` and a reference, how many are wrong (is the check right when it speaks?).
- **Pass:** at least 20 sheets with a reference and **0 wrong**, and `outside` wrong in at least 80% of its sheets with a reference.
- **Kill:** two or more wrong among the "too few" sheets, or "outside" wrong in under 50% (then S20 is not a good witness at all).
- Between: reported, not adopted.

## Test A: a declined corner (S3)
Population: 2nd-edition sheets whose hard signals are only `S3 corner declined` (one declined corner and three accepted; sheets with two or more declined are listed apart). Would-be placement as above (frame from the catalogue cell and the three accepted corners).
Part 1 (no reference needed): **hide-one test** on the 2nd-edition sheets placed in `clean-b` with four accepted corners: drop each corner in turn, refit from the other three with the same frame, D against the four-corner fit. Reports how well three correct corners restore the fourth.
Part 2: the S3-only sheets with a reference: n, right, wrong.
- **Pass:** hide-one: at least 99% of cases D <= 100 m; and S3-only sheets with a reference: at least 20, **0 wrong**.
- **Kill:** two or more wrong among the S3-only sheets (the three accepted corners are not enough; the earlier 4th-corner fill failed for the same reason).
- Else reported, not adopted.

## Test C: S10 false alarms (1st edition and 2nd edition)
S10 = opposite sides disagree. For every sheet with S10 as a signal and a reference: right/wrong by the same D (1st edition: `deviation_m` vs the reference's, no more than 100 m above). Reports how often S10 fires on a right placement (false alarm) and on a wrong one (catch). No change is proposed unless false alarms exceed 25% of the S10 sheets with a reference and the catches are kept: then the next step is a cross-validated limit on all sheets, not on these.

## What counts as won
A category counts as **winnable** only if it passes its test. The report gives the count that would be added, the wrong ones among them, and whether 455 would be reached: 416 + added. Nothing is applied to a run.

## Amendment 1 (18 Dec, before any number)
Test A part 2 scores the **would-be placement as the pipeline made it** (`grid-trial-561-refined.json`, four corners; the declined corner keeps the finder's own best position), not a refit from three corners: the saved files do not say which corner was declined. The hide-one test (part 1) is the three-corner test. Thresholds and kill results are unchanged.

## Amendment 2 (18 Dec, after the first run of the script, before the hide-one number is read again)
The first hide-one implementation was **vacuous**: it took the ground position of each corner from the four-corner fit itself, so a refit from three corners reproduced that fit by construction (median 1.5e-9 m). That number is void and not used. Fixed rule: the ground position of each corner is the **sheet's frame** (`frame_km` of the trial file, in the series' grid projection), so the test asks how far a placement from three corner pixels and their frame positions is from the placement of all four. Pass and kill unchanged. The other results of the first run (tests B, C, and A part 2) did not use this step and stand.

## Amendment 3 (18 Dec, before the hide-one number is read)
The second implementation put the frame (`frame_km`) in the projection's metres with no offset and gave a 1,220 km error: the frame is in a kilometre grid with a false origin (about 700,000 m east and 1,000,000 m north, less the file's `shift_m`). **One global offset** is taken from the data: the median over all placed sheets and all four corners of (placement at the corner pixel - frame position). It is the same for every sheet and every hidden corner, never fitted per sheet (a per-sheet offset would absorb exactly the shift a wrong corner causes). The offset is reported with the result.

## Results (18 Dec; `scripts/placement/clean_b_fix_tests.py`, numbers in `clean-b-fixes-result-2026-12-18.json`)

| Test | Result | Rule | Verdict |
|---|---|---|---|
| **B, S20 "too few ticks" only** | 19 sheets, 17 with a reference: **16 right, 1 wrong** (Mahaxay (W), 1,924 m), 2 without a reference | pass: >= 20 with a reference and 0 wrong; kill: >= 2 wrong | **between: reported, not adopted** (17 < 20, and 1 wrong) |
| B, S20 "outside" | 21 sheets with a reference (any other signal too): **17 wrong** = 81%; "outside" alone: 10 of 12 wrong = 83% | pass: wrong in >= 80% | **S20 is a good witness when it speaks** (pass) |
| **A part 1, hide one corner** | 254 placed sheets, 1,016 cases: **1,007 within 100 m = 99.1%**; median 32 m, 95th percentile 77 m, worst 108 m. Global offset -699,486 m / -1,000,027 m | pass: >= 99% | **pass** |
| **A part 2, S3 only** | 14 sheets, 12 with a reference: **7 right, 5 wrong** (109, 115, 116, 121, 134 m: all just over the 100 m line) | pass: >= 20 and 0 wrong; kill: >= 2 wrong | **KILL** |
| A, S3 with other signals | 27 sheets, 17 with a reference: 4 right, 13 wrong | not scored by the rule | the declined corner comes with a real error |
| **C, S10** | 2nd edition: 13 with a reference, **11 wrong (caught)**, 2 right (false alarms). 1st edition: 4 with a reference, 2 caught (Hanoi (W), Stung-Treng (W)), 2 false alarms (Thanh-Hoa (W), Hon-Dau (E), by `deviation_m`). Together 4 false alarms of 17 = 24% | change only if false alarms exceed 25% | **no change** (24%; per edition the 1st is 2 of 4, too few) |

## What it means
- **Nothing is adopted.** The count stays at 416.
- Even if everything had passed it would not reach the line: all 19 "too few" sheets plus all 14 S3-only sheets give about 449, under 455, and 6 of those would be wrong.
- **S20 and S10 do what they were meant to do:** they send away mostly wrong placements (S20 outside 81%, S10 about 76%). The wrong ones they miss are few; the right ones they send away are the cost.
- **The 3-corner restore works when the three corners are right** (99.1%), so a declined corner is not the problem. A wrong *accepted* corner is: that is the Kompong Thom (W) pattern, where nothing checks one corner against its neighbours.
- S3-only sheets that would be placed from the trial are off by 109-134 m: just over the bar. A wider bar (150 m) would change the verdict; that is a bar change and needs Tuệ's yes, and it would be a choice made after seeing these numbers.
- **The way to the 455 line is not through these checks.** The remaining gap (39) sits with the 19 sheets typed by a person (not winnable without a person) and the hard core. A second independent corner witness for the finder (a different kind of evidence, not the same finder again) is what is missing.
