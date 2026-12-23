# Scout card v2: features read from the scan, and do they predict trouble? (17 Dec; rule fixed before any feature is computed)

**Why.** The card made in stage 0 (`scout_card_561.py`) takes its style from the catalogue ("stand-in for the scout"): nothing comes from the image. Today's failures were image things: a double frame (the 170 px line choice), a blank or sea corner (nothing for the colour test), a km grid overprint (tick decoys), a stamp or a small scan. The catalogue is a claim; the card should be read from the scan.
**Scope.** The 348 2nd-edition sheets. Local files only, no fetching, no spend: side-finder lines (`corner-finder/sides/lines.json`), the cached 600 px corner windows (`corner-refine-561/`), the tick reader's crops (`tick-v3-all/accepts.json`), the sheet JSONs (image size, stored corners).
**Features (fixed list; computed the same way for every sheet):**
1. *Frame lines*: for each side, the number of long lines the side finder found and the spacing between the outermost two; summarised as min and max count over the four sides and the largest spacing (px).
2. *Corner fill*: for each of the four corner windows, the share of non-paper colour (Lab chroma above 8) in the quadrant that lies inside the frame; summarised as the minimum over the four corners and the number of corners under 5%.
3. *Corner ink*: for each corner window, the dark-pixel share in the quadrant outside the frame (stamps, handwriting, outer border); the maximum over the corners.
4. *Scan size*: frame width and height over the median standard sheet (the frame-size signal), image aspect, and the black share along the right and bottom image edges (scan border).
5. *Ticks*: accepted tick crops per axis (reader v3).
Incumbent (baseline): the card as it is now: half E/W, frame rule, survey years and scales.
**Outcomes (trouble), taken from files that exist, never from the features:**
T1 a corner was declined by the vote (S3) in `fresh-e`; T2 the tick check did not pass (S20: outside or too few ticks) in `fresh-e`; T3 the side finder and the saved corners differ by more than 12 px at some corner (the 23 sheets).
**Method.** Logistic regression (L2, fixed strength 1.0) and a gradient-boosted tree (100 trees, depth 2, fixed), each with 5-fold cross-validation by sheet, seed 20261222; the score of a sheet always comes from a model that never saw it. No threshold is chosen. Reported: cross-validated AUC with a 95% interval from 2,000 resamples of sheets (same seed), for the incumbent features, the image features, and both; and the single features' AUCs for reading only.
**Pass (fixed now): the image card is useful for routing if, for at least one outcome among T1 and T2, the cross-validated AUC of image features alone has a lower 95% bound above 0.65, and the paired difference (image minus incumbent) has a lower 95% bound above 0.** Both parts, one outcome is enough; the others are reported.
**If it passes,** a route rule is written from the best features on a fresh run's data (not on these sheets' cut-offs), and each use is judged by the fresh run. **If it fails,** the card stays and this note says which features carried no information.
**Stated limits.** 348 sheets, 41 declined, about 85 tick-flagged, 23 on T3: small; intervals will be wide. The outcomes come from the same pipeline the features are meant to help, so this measures whether the image shows trouble, not yet whether routing on it improves placement.

**Amendment (17 Dec, before any feature was computed):** the scan's edge pixels are not stored locally, so feature 4's "black share along the right and bottom image edges" becomes "share of near-black pixels (grey under 10) in the four corner windows" (the black beyond the scan edge shows in them). Nothing else changes.

## Result (17 Dec, scored once; `scout_card_v2.py`, `work/placement/looks/scout-card-v2-{features,result}.json`)
Cross-validated AUC, 348 sheets, 95% interval from 2,000 resamples.
| Outcome | image features | incumbent (catalogue card) | image − incumbent |
|---|---|---|---|
| T1 declined corner (41) | logistic 0.868 [0.80, 0.92]; boosted 0.872 [0.81, 0.92] | 0.758; 0.865 | logistic +0.110 [0.061, 0.165]; boosted +0.006 [−0.044, 0.055] |
| T2 tick check not passed (66) | logistic 0.879; boosted 0.934 [0.89, 0.97] | 0.841; 0.814 | logistic +0.037 [−0.038, 0.111]; boosted +0.119 [0.060, 0.182] |
| T3 finders differ (23) | 0.741; 0.789 [0.68, 0.88] | 0.754; 0.767 | −0.013; +0.022 (both span 0) |
**Verdict: PASS** on the rule as written (T1 logistic: lower bound 0.80 > 0.65 and paired 0.061 > 0; T2 boosted: 0.89 and 0.060).
**Read it with care.**
- T2 is partly circular: the tick counts are among the features and T2 is defined by the tick check. Count only T1 as the honest pass, and it passes for the logistic model only; the boosted tree on the old card already reaches 0.865, so the image adds nothing there.
- Strongest single features: the number of long lines on a side (T1 AUC 0.85, T3 0.75) and the spacing between the outer two (0.83, 0.76): a double frame is visible in the image and predicts declines. Fewer accepted ticks also predicts trouble (AUC 0.17–0.24 means the reverse direction).
- T3 (the sheets we care about) is not predicted better than by the catalogue card (0.74–0.79, intervals overlap): 23 sheets are too few.
- Not yet shown: that routing on these features places more sheets or fewer wrong ones.
**Next (new rule first):** drop the tick features from the image set and re-ask T1 and T3 with frame-line features alone; and make the double-frame flag (lines ≥ 3 on a side or outer spacing above a cut fixed by cross-validation) an explicit card field for the corner step, judged on the fresh run.

## Re-test: frame-line features only (rule fixed 17 Dec, before it is run)
**Why.** T2 used tick counts as features, so it was circular, and the T1 pass held for one model only.
**Change.** The image features are only the three frame-line ones: `lines_min`, `lines_max`, `spacing_max`. Everything else (data, folds, seeds, models, intervals) is as above. Outcomes: T1 and T3 only (T2 dropped).
**Pass (fixed now):** for T1 **or** T3, in **both** models (logistic and boosted), the AUC lower 95% bound is above 0.65 and the paired difference over the incumbent card has a lower bound above 0. Both models, to rule out one lucky fit.
**If it fails,** the double-frame flag stays an idea, and the note says so.

### Re-test result (17 Dec, scored once; `scout-card-v2-lineonly.json`)
| | frame-line features | catalogue card | difference |
|---|---|---|---|
| T1 logistic | 0.830 [0.76, 0.90] | 0.758 | +0.073 [0.016, 0.132] |
| T1 boosted | 0.853 [0.78, 0.92] | 0.865 | −0.012 [−0.071, 0.044] |
| T3 logistic | 0.729 [0.60, 0.84] | 0.754 | −0.025 [−0.129, 0.069] |
| T3 boosted | 0.583 [0.44, 0.72] | 0.767 | −0.184 [−0.344, −0.016] |
**Verdict: FAIL** (needs both models above the catalogue card). The frame-line count and spacing predict declined corners well (AUC 0.83–0.85) but no better than what the catalogue card already holds for the boosted model, and they do not predict the disputed sheets (T3). The double-frame flag stays an idea; the first pass is not confirmed.
