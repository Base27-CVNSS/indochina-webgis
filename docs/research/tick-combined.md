# Combined tick rule: rule, fixed before the test (17 Dec)

**Rule.** S20 passes a sheet when either tick finder (old: strongest stroke; label: `tick-label-finder.md` v2) gives pass under the frozen band. Otherwise the verdict of the old finder stands.
**Test sheets.** Every 2nd-edition sheet that S20 flagged in `fresh-d` (85) and that has a reference placement in `corpus-o` to compare with: 36 right (≤100 m from reference), 13 wrong (>1 km), 5 in between (counted as wrong here). Labels by comparison with the reference, set before the label finder is run on them.
**Pass.** Wrong sheets passed: **0 of 18**. Gain reported: right sheets passed out of 36. If any wrong sheet passes, the combined rule is not used.
The 31 flagged sheets with no reference: reported for information only.

## Result (17 Dec, scored once): PASS
| Truth (vs `corpus-o`) | combined: pass | outside | too few |
|---|---|---|---|
| wrong (18) | **0** | 16 | 2 |
| right (36) | **10** | 8 | 18 |
| no reference (31) | 1 | 5 | 25 |
Wrong sheets passed: 0 of 18 (mark met). Gain: 10 right sheets out of 36 (+1 with no reference), so `fresh-d` would place about 412 + 11 = 423 if nothing else changes. The 18 right sheets with too few ticks need the re-harvest, not this rule.
Next: wire the label finder into the `tick-frame` stage (crops, OCR through `vma_place/ocr.py`, combined verdict), then one named run (Tuệ's yes).
Files: `work/placement/looks/ticks-label-flagged.json`, `combined-labels.json`.
