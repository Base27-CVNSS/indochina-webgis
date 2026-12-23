# The 150 sheets the clean run sent to a person (18 Dec 2026)

Run `2026-12-17-clean-b`: 416 of 566 placed, 150 to a person (2nd edition 94, 1st edition 56). The line is 455, so **39 more sheets** would pass.
Sheet-by-sheet list: `clean-b-failures-2026-12-18.tsv` (edition, sheet, category, whether `corpus-o` placed it, its signals).
"Lost" = `corpus-o` placed it, "never" = `corpus-o` did not either. A category is a cause, not a fix. **No cut-off is to be chosen on these sheets**
(`feedback-tune-without-overfitting`): each fix below needs its rule written first and a held-out test.

| Cat | What stopped the sheet | 2nd | 1st | Lost / never | Is it fixable? |
|---|---|---|---|---|---|
| A | **A corner declined** (S3): the corner finder's vote declines one corner | 41 | | 29 / 12 | Yes, in principle. Tried and failed 17 Dec: unified finder, label finder alone, 4th-corner fill. Open: a second witness for the declined corner |
| B | **Tick check S20**: too few ticks (38 over all signals) or ticks outside the frame (27) | 33 | | 29 / 4 | Partly. "Too few ticks" is missing evidence, "outside" is evidence against; they need not be treated alike. The band was frozen before the run |
| C | **Opposite sides / shape disagree** (S10, S11b, S14): a bad corner | 5 | 18 | 5 / 18 | Mostly correct calls (Hanoi (W), Stung-Treng (W)); 2 false alarms found (Thanh-Hoa (W), Hon-Dau (E)). Do not loosen on these sheets |
| D | **Ticks disagree with the catalogue** (S12, S7) | 15 | | 1 / 14 | Hard core; the reference never placed them either. No fix now |
| F | **Frame typed by a person in `corpus-o`** | | 19 | 19 / 0 | **Expected loss**: the bare start has no typed values. Not a fault |
| G | **Cell not read, no frame of its own** (S15, S17) | | 11 | 4 / 7 | Partly. Print vote (52 ties) and the twin (needs the 2nd edition's sheets: Mahaxay (E) lost its twin because both its 2nd-edition sheets went to a person) |
| H | **Print contradicts the catalogue cell** (S19) | | 7 | 0 / 7 | Never placed by the reference either; may be real catalogue errors |
| E | Other | | 1 | 0 / 1 | Vientiane Ban Keun, fewer than 2 corners |
| | **Total** | 94 | 56 | 87 / 63 | |

## What would pay
- **Lost sheets that are not expected loss:** 87 − 19 = **68**. The gap to the line is 39, so a fix must win back more than half of them.
- **A and B are 58 of the 68** (29 + 29), the only categories big enough.
- C is mostly the checks working; F is not fixable; D and H are the hard core (never placed).

## Fix candidates (each: one test, rule first, held-out sheets, kill result)
1. **B, tick check.** Split by cause: a sheet with "too few ticks" has no evidence against its frame. Test: for those sheets, accept when an independent witness that does not use ticks (grid ruler S6, diagram fit, relief) agrees with the frame; the witness must be tested first on the sheets where the ticks do speak (outside = wrong). Kill: any accepted frame the ticks later show wrong, or no independent witness for most of them.
2. **A, declined corner.** Test: a second finder or the sheet's own frame size as a witness for the declined corner only, scored on the sheets where all four corners are accepted (hide one, restore it). Kill: restores wrong at more than 1% (the earlier fill failed this).
3. **C, S10 false alarms.** Test the S10 limit by cross-validation on all sheets with a known outcome, not on the two found here. Low gain (2 sheets).

Everything above runs on saved files and costs no tile requests; the tick and corner tests may need a model rerun (ask first).

## Look at A, B and C before improving them (18 Dec, "improve a b c")
Saved files, plus 20 tile requests (two top margins, no upload). Not a test; no number is a result of a rule.

- **No second corner witness exists in the saved files that can help.** Relief (the DEM fit) covers 131 of 348 sheets and is coarse: right placements have a median offset of 509 m, so a 100-230 m error cannot be told from a good sheet; three of the wrong ones (1.1-2.3 km) sit at 525-1,454 m, inside the spread of the right ones. Diagram fit exists for 215 sheets but measures the frame's cell, not an edge. The grid ruler has gaps on only 5 sheets. So A and C wait on a new kind of witness, not on one we already hold.
- **B is mostly not a corner problem.** Of the 17 "too few ticks only" sheets with a reference, 16 have the right placement. For the 38 "too few" sheets, 36 lack longitude ticks (fewer than 2 accepted): the harvest found no tick on whole top and bottom strips (for example Muong-Te (W), Kratie (E)). The two top margins looked at (Muong-Te (W), Luc-An-Chau (E)) print **a longitude label only about every 20 minutes** (two labels across the whole sheet) with a graduated bar of unlabeled divisions between. The reader targets a label every 0.1 degree, so on these sheets the labels it looks for are not printed. The evidence is **scarce by print, not missed by the finder**: the rule "at least 2 ticks on each axis" asks for labels these sheets do not carry. Looks: `/private/tmp/claude-501/s/160280894724/scratchpad/ticklook/` (`Muong-Tè_W_top.png`, `Luc-An-Chau_E_top.png`; scratchpad, not kept).
- Idea for B (not run): the unlabeled divisions of the bar carry position once one or two labels anchor the scale. Reading them is a new reader, not a threshold change.
