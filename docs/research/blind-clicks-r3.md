# Blind corner clicks, round 3: a truth for the corner finders (17 Dec; rules fixed before the draw)

**Why.** The saved corners (`corners-refined-all-561.json`) are off the frame on the corners where the side finder and the saved file disagree: the side finder is right on 19 of 32, the file on 7, 6 unclear (`corner-rescue.md`). The side finder (16 Dec) and the unified network (17 Dec) failed against that file. A truth that does not come from any finder is needed to judge them.
**Method (as rounds 1 and 2, `edge-finder-561.md`).** Tuệ clicks corners blind in 480 px windows, one window at a time, with no finder output shown. Click the corner of the thin inner frame line, the one the tick marks stand on, which is the inner corner of the corner label box ("…K" and "…K.5" labels), not the thick outer border. Enter saves; `u` = cannot find it.
**Draw (fixed now).** `CORNER_ROUND=3 corner_clicks_561.py draw`, seed 20261221: 20 sheets drawn at random from **every** 2nd-edition sheet not used in rounds 1 and 2 (308), with **no** exclusion for sheets looked at or flagged (the earlier draws left those out; they are the hard ones), 4 corners each, plus 10 repeat windows for click noise. Window centre moved off the stored corner by up to 140 px. Tiles from tiles.maparchive.vn only (about 500 requests). The draw file holds the window boxes only.
**Truth.** Tuệ's first click per window. Unfound corners are left out for every finder alike. Click noise from the 10 repeats is reported.
**Finders scored once, on the same corners (2nd edition only):** the saved file (refined finder, no declines); version 2 (the 9-start vote of the fresh run: `corners-refined-all-561.json` in the fresh-run copy, declines kept); the side finder v3 (`corner-finder/sides/corners-side.json`); the unified network (`corner-finder/unified/result.json`). All four files are frozen before the draw; their sha256 are in this note.
**Reported per finder:** corners answered; of those, within 12 px of the click; corners over 12 px (wrong accepts); sheets with all four corners answered; sheets with a corner over 12 px; median and p90 error.
**Pass (fixed now) for the side finder and for the unified network, each against version 2:** (i) it answers all four corners on **at least as many sheets** as version 2, **and** (ii) the number of sheets with a corner over 12 px from the clicks is **not more** than version 2's. Both parts, on these 20 sheets. A finder that passes is judged again on the fresh run (the old rule stays: it is the fresh run that counts). The saved file is reported beside them, not scored.
**Stated limits.** 20 sheets is small; counts carry wide intervals and I will give them. One reader. The clicks are for the 2nd edition only; the 1st-edition finders need their own set.

**Frozen files (sha256, first 12):** saved file `dc134b8245bb`; version 2 (fresh-run vote) `e8c3a092c053`; side finder v3 `7efcb6697097`; unified network `c867757e8d58`. The click script with the round-3 seed and pool is committed with this note.

## Result (17 Dec, scored once; `score_r3_finders.py`, `corner-clicks-561-r3-score.json`)
78 of 80 first clicks (one sheet, a43b9aba, had its two west corners unfound; its 4 windows incl. repeats) → **19 sheets, 76 corners scored**. Click noise: median 1.1 px, max 1.8 px (8 repeats).
| Finder | answered | within 12 px | over 12 px | sheets all 4 answered | sheets with a corner over 12 px | median / p90 px |
|---|---|---|---|---|---|---|
| saved file | 76 | 76 | 0 | 19 | 0 | 1.0 / 1.9 |
| version 2 (vote) | 75 | 75 | 0 | 18 | 0 | 1.0 / 1.9 |
| side finder v3 | 76 | 76 | 0 | 19 | 0 | 2.8 / 5.5 |
| unified network | 76 | 76 | 0 | 19 | 0 | 1.0 / 1.9 |
**Rule verdict: side finder PASS, unified network PASS** (19 ≥ 18 sheets answered; 0 ≤ 0 sheets with a corner over 12 px).
**What this does not show.** None of the 19 sheets is one of the 23 where the finders disagree: the random draw hit none of them. All four finders are right on every ordinary sheet, so the test cannot tell them apart. The unified network matches the saved file to the pixel (it was trained on it), so its pass says nothing about the double-frame and label-box sheets. The only gain: the side finder answers the one corner version 2 declined, at 2.8 px median.
**Read:** the saved file is right on ordinary sheets (0 of 76 off) and wrong only on the hard ones, as the look found. A truth for the hard sheets needs a second draw aimed at them: the 23 disputed sheets (92 corners) plus 20 random controls, drawn by a rule fixed first. No bar moved; the pass stands as written but is not used to switch finders.
