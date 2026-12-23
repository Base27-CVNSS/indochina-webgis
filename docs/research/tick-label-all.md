# Label finder on every harvested tick: rule, fixed before the test (17 Dec)

**Why.** The re-harvest was planned for the sheets S20 stops with "too few ticks". Check first: all 51 such flagged sheets were harvested; the v3 reader declined the crops. A re-harvest from fresh corners would cut the same crops, so it is dropped (no tiles fetched).
**Rule.** The label finder (`tick-label-finder.md` v2, unchanged) runs on every harvested tick crop, not only the ones v3 accepted. A tick counts when the OCR finds the expected printed value at the expected place. The S20 verdict from these ticks joins the combined rule: pass if the old finder, the label finder on accepted ticks, or the label finder on all harvested ticks passes.
**Test sheets and truth.** The same 85 flagged sheets and the same frozen labels (`combined-labels.json`: 36 right, 18 wrong, 31 no reference).
**Pass.** Wrong sheets passed: **0 of 18**. Gain reported over the combined rule (10 of 36).

## Result (17 Dec, scored once): PASS
| Truth | pass | outside | too few |
|---|---|---|---|
| wrong (18) | **0** | 18 | 0 |
| right (36) | **12** (combined rule alone: 10) | 8 | 16 |
| no reference (31) | 7 (was 1) | 5 | 19 |
Wrong passed 0 of 18 (mark met). Used in the stage with `TICK_LABEL_ALL=1`. The 16 right sheets still "too few" have fewer than two printed values the OCR can read on an axis.
