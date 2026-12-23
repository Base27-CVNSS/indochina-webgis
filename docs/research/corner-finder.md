# Learned rough-corner finder: pre-registered test

Written 2026-12-16. Sections up to "Validation results" were committed (48c28eb7) before the test split was scored; the test result was appended after.

## Question
Can a small network trained on known frame corners put every corner of a sheet it never saw close enough for the existing fine step to take over, starting from a 1024-px overview of the whole scan? Three hand-written attempts failed (S14 first-edition rough step 88% against 90% needed; a frame-size pass; the layout scout, 18 of 30, `layout-scout-561.md`).

## Labels
Full-resolution pixel corners NW, NE, SE, SW.
- 2nd edition: `work/indochine-100k/grid-trial-561-refined.json`, `sheets[i].corners`, for sheets placed in `work/placement/runs/indochine-100k/2026-12-16-corpus-o/indochine-100k-2nd/routing.json`. 310 sheets.
- 1st edition: `work/indochine-100k/corner-audit-325/model-v2/corners-all.json`, entries with `ok` true and `new` set, for sheets placed in the 1st-edition `routing.json` of the same run, only sheets with all four corners. 179 of 189 placed sheets.
- Excluded by name in both editions (labels unreliable): Ha-Lang (W), Kompong-Cham (W), Lang Son (E), Pa-Kha (E), Pa-Kha (W), Paksane (W), Phsar Oudong (E), Phsar Oudong (W), Phu Diên Châu (E), Quan-Ba (E), Sam-Neua (E), Savannakhet, Svay-Rieng (E), Thanh-Ba (W), Vang Vieng (W).
- Paths were found in the worktree (`~/Work/Projects/vma-indochine`); the main checkout lacks these files. The label files are the pipeline's own corners; the 1st-edition labels come from a U-Net started at earlier placements.
- Manifest: `work/indochine-100k/corner-finder/manifest.json`.

## Split (saved in `split.json` before any training)
Per edition, eligible uuids sorted, shuffled with `random.Random(20261218)`, first 15% (rounded) test, next 15% validation, rest train. 2nd edition: 218 train, 46 validation, 46 test. 1st edition: 125 train, 27 validation, 27 test. Test corners: 184 and 108.

## Images
`https://iiif.maparchive.vn/iiif/<uuid>/full/1024,/0/default.jpg` and `info.json` (for full size) for all 506 sheets (489 eligible and 17 excluded records). Forty sheets were reused from the layout scout cache. Requests logged in `requests.log`: 937 lines (cap 1,200; includes 3 transient errors that were retried, and one manual `info.json` latency check). User-Agent `vma-placement-check`. No 429 or 5xx.

## Reach rules
2nd edition: within 60 full-resolution px of the label (the refine step searches +-60 px). 1st edition: S14 gives "within 100 pixels" of the rough corner (346 of 392, 88%; 90% needed), so 100 px.

## Frozen method
Code: `cf.py` (model, loss, augmentation, decoding), `train.py`, `score.py`. One model for both editions (no edition input).
- Input: overview resized (squashed) to 512 x 736, RGB 0-1, plus two coordinate channels (x, y in -1..1).
- Network: small U-Net, channels 16/32/48/64/96, 3x3 conv + batch norm + ReLU, max-pool down to 1/16, three dilated convs (2, 4, 8) at 1/16, bilinear up with skips to 1/2 resolution; 4 output heat maps (NW, NE, SE, SW). 585,460 parameters.
- Target: Gaussian, sigma 4 px (2 cells of 2 px) at the label; loss CenterNet focal (alpha 2, beta 4), positive = the cell nearest the label.
- Augmentation: scale 0.9-1.1, rotation +-2 degrees, shift +-4% of the image, contrast 0.7-1.3, brightness +-0.1; no flips.
- Training: train split only; AdamW, weight decay 1e-4, OneCycle peak 3e-3, batch 4, 60 epochs planned, seed 0, Apple GPU (MPS), 50 min.
- Decoding: per heat map the argmax, then the centroid of squared heat over a 7 x 7 window around it; scaled to full resolution by width/512 and height/736 of the full image.
- Epoch choice: validation every 4 epochs, kept the first epoch with all validation corners within reach in both editions and the lowest 90th percentile: epoch 36 (later epochs were not better: 1st-edition validation 0.991 with one corner 626 px off).
- Weights: `work/indochine-100k/corner-finder/both.pt` (gitignored), sha256 `c9d140b48a67f2f34c73f0b9f7df8f972eed60cee91b984818b2fde69c749fdf`.
- Training notes: a first start used a positive test `t > 0.97` that missed most corners; it was stopped after 8 epochs, the positive was changed to the nearest cell, and training was restarted. No test sheet was scored in either run.

## Rule (fixed before any data)
- Split by sheet, per edition, with `random.Random(20261218)` over the sorted eligible uuids: 70% train, 15% validation, 15% test. Saved to `split.json` BEFORE training.
- Within reach: 2nd edition within 60 full-res px of truth. 1st edition: the reach in S14 (100 px).
- PASS: in EACH edition, at least 95% of test corners within reach, and no test corner more than 600 full-res px off.
- KILL: below 90% in either edition.
- Between: failed, not killed.
- Also report per-corner error median / 90th percentile / max per edition, and per-corner-type rates.
- The test split is scored ONCE with the frozen model.

## Validation results (development; the model was chosen on these)
| Edition | corners | within reach | median px | p90 px | max px |
|---|---|---|---|---|---|
| 2nd (60) | 184 | 100% | 7.1 | 15.8 | 39 |
| 1st (100) | 108 | 100% | 9.0 | 17.3 | 59 |

Validation is slightly optimistic: the epoch was picked on it.

## Test result (scored once, frozen model, 2026-12-16)

| Edition | corners | within reach | median px | p90 px | max px | corners over 600 px | sheets with all 4 within reach |
|---|---|---|---|---|---|---|---|
| 2nd (60 px) | 184 | 98.9% (182 of 184) | 8.0 | 18.3 | 82 | 0 | 45 of 46 |
| 1st (100 px) | 108 | 96.3% (104 of 108) | 10.5 | 23.5 | 390 | 0 | 23 of 27 |

Per corner type, share within reach:

| Edition | NW | NE | SE | SW |
|---|---|---|---|---|
| 2nd | 97.8% | 100.0% | 100.0% | 97.8% |
| 1st | 100.0% | 96.3% | 92.6% | 96.3% |

Corners out of reach: 2nd edition, Pursat (E) NW 82 px and SW 66 px (its NE and SE are 42 and 41 px). 1st edition, Pak-sane (W) SE 124 px, Ke - Bao (W) SE 145 px, Hon -Dau (W) NE 160 px, Paksane (E) SW 390 px. Per-sheet errors: `work/indochine-100k/corner-finder/test-result.json`.

**Verdict: PASS in both editions** (2nd edition 98.9% against 95% needed; 1st edition 96.3% against 95% needed; largest error 390 px against the 600 px limit).

## Caveats
- The labels are the pipeline's own corners (2nd edition: refined corners; 1st edition: a U-Net started at earlier placements), not independent hand marks. The finder learns what the pipeline already calls the corner.
- 1st edition passes by one corner (104 of 108; 103 needed); the 95% bound on 108 corners is wide. 27 test sheets per edition.
- One training run, one seed; the epoch was chosen on validation (100% there).
- Reach is the distance the fine step searches (2nd edition 60 px) or S14's 100 px (1st edition). Whether the fine step then settles each corner on the true line was not tested here.

## Development information: the 15 excluded sheets (not scored, not counted)
Predicted corners in full-resolution pixels, with the distance from the current label in `grid-trial-561-refined.json` (2nd edition entries) or `corners-all.json` (1st edition entries). Full table: `work/indochine-100k/corner-finder/excluded-predictions.json`. The model's peak heat per corner is also stored there.

| Sheet (label source) | pred NW | pred NE | pred SE | pred SW | distance from label NW / NE / SE / SW |
|---|---|---|---|---|---|
| Kompong-Cham (W) (2nd) | 181, 363 | 2800, 362 | 2798, 3847 | 194, 3861 | 56.8 / 74.8 / 7.4 / 81.9 |
| Pa-Kha (E) (2nd) | 356, 726 | 4787, 722 | 4768, 6651 | 348, 6644 | 4.8 / 14.7 / 6.6 / 8.3 |
| Phsar Oudong (W) (2nd) | 170, 360 | 2780, 364 | 2782, 3863 | 168, 3873 | 55.1 / 59.3 / 75.6 / 7.0 |
| Lang Son (E) (2nd) | 390, 705 | 4825, 725 | 4771, 6655 | 363, 6626 | 13.3 / 164.3 / 249.5 / 171.7 |
| Phu Diên Châu (E) (2nd) | 384, 680 | 5957, 690 | 5993, 6588 | 390, 6580 | 18.6 / 48.6 / 173.7 / 172.0 |
| Ha-Lang (W) (2nd) | 318, 599 | 4744, 597 | 4748, 6527 | 313, 6519 | 10.0 / 189.0 / 162.5 / 13.4 |
| Sam-Neua (E) (2nd) | 298, 619 | 4681, 626 | 4715, 6518 | 320, 6530 | 11.6 / 24.1 / 184.7 / 179.2 |
| Savannakhet (2nd) | 300, 677 | 5513, 684 | 5502, 6372 | 285, 6582 | 10.7 / 15.7 / 407.4 / 175.4 |
| Vang Vieng (W) (2nd) | 359, 1163 | 5844, 635 | 5838, 6554 | 1446, 6530 | 548.8 / 24.5 / 11.3 / 1146.7 |
| Svay-Rieng (E) (2nd) | 303, 650 | 4702, 647 | 4752, 6552 | 324, 6549 | 57.6 / 19.1 / 593.5 / 572.1 |
| Thanh-Ba (W) (2nd) | 374, 654 | 4765, 660 | 4773, 6592 | 357, 6572 | 11.7 / 14.4 / 7.6 / 7.8 |
| Phsar Oudong (E) (2nd) | 183, 376 | 2797, 370 | 2777, 3868 | 173, 3872 | 81.7 / 73.6 / 14.1 / 58.5 |
| Paksane (W) (2nd) | 380, 572 | 4796, 578 | 4798, 6512 | 377, 6468 | 5.2 / 3.4 / 12.3 / 79.7 |
| Quan-Ba (E) (2nd) | 364, 737 | 4771, 723 | 4761, 6652 | 322, 6616 | 160.7 / 17.0 / 4.6 / 145.1 |
| Pa-Kha (W) (2nd) | 309, 686 | 4736, 670 | 4738, 6617 | 317, 6606 | 7.2 / 20.7 / 10.8 / 1.9 |
| Savannakhet (1st) | 979, 523 | 5398, 550 | 5393, 6438 | 979, 6453 | 21.6 / 11.0 / 8.9 / 9.0 |
| Thanh-Ba (W) (1st) | 362, 612 | 4790, 595 | 4814, 6505 | 380, 6508 | 8.4 / 6.8 / 4.8 / 3.5 |
