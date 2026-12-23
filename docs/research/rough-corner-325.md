# 1st edition: can the machine find the rough corner without the published one? (rule, 16 December 2026, before any score)

**Fault found.** The corner network reads a 600 px window that was cut centred on the corner already published, some of those set by Tuệ. `corner-finder2-325.md` says so; the paper does not. "Placed without manual input" is too strong for the 1st edition until this is fixed.

**Method.** From the small picture of the whole sheet (a half or quarter of full size) find the thick outer border on each side: the strongest narrow dark line in the outer part, in three stretches, joined by a line. The map corner lies a fixed distance inward.
Distances and cut-offs are set on the 120 sheets used to build the network (training and validation). The frozen network then runs at the rough corner instead of the window centre. The published corner is used for nothing but scoring.
The windows on disk are kept (no fetch), so a rough corner more than 100 px from the window centre counts as lost, though a new window could save it.

**Score, once, on the 98 other sheets (392 corners), against the network's own answer from the old window centre:**
- **A.** at least 85% of the corners answered before are still answered;
- **B.** at most 2% of the new answers lie more than 12 px from the old ones;
- **C.** rough corner found within 100 px on at least 90% of corners.
All three: the step replaces the published corner in the pipeline (next version, full rerun). Otherwise the paper says that the 1st edition is refined from earlier corners.

**Limits.** The network was built on 120 sheets' published corners. That use stays, and is stated in the paper. The old answers are the yardstick, not the truth.

**Fixed before the held-out score (16 December).** Sheet counts above corrected from 100/118 to 120/98 (a slip; the split itself is the old one). Half sheets have no border on the cut side, so that side is looked for within 200 px of where a 37.5 by 50 km frame puts it, and placed there if no line is seen. Half (W or E) comes from the sheet's catalog name. Building sheets: 459 of 480 corners within 100 px.

## Result (held-out sheets, scored once, 16 December): FAIL, by C

| Mark | Needed | Found |
|---|---|---|
| A. corners answered before, still answered | 85% | 339 of 382 (89%), pass |
| B. new answers more than 12 px from the old | at most 2% | 0 of 339, pass; median 0.25 px |
| C. rough corner within 100 px | 90% of corners | 346 of 392 (88%), **FAIL** |

The step is not adopted. The 1st-edition pipeline still starts from the published corner, and the paper now says so.

**What it does show.** Where the rough corner falls in reach, the network gives the same corner without being told where to look: 0 of 339 differ by more than 12 px. Agreement with the old answers is not proof that the corners are right.
**Where it fails.** 37 corners fall more than 100 px from the centre of the kept window, most of them on the cut side of a half sheet, where no border is printed. 6 have no border line at all (Ban Sot (E), Keng-Kabao).
**After the fact, not a pass:** 95 of the 98 sheets keep at least two corners, the number the pipeline needs. Cutting a new window at the rough corner could save some of the 37, but these sheets have now been seen, so that would be development.
