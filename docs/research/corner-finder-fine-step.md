# Corner finder, then the fine step: pre-registered test

Written 2026-12-16, before any refined corner was computed from the finder's guesses. Follows `corner-finder.md` (passed).

## Question
Starting only from the finder's rough corners on sheets it never saw, do the existing fine steps settle on the corners the pipeline uses now?

## Method (all frozen)
- Sheets: the finder's test split (`split.json`): 46 second-edition, 27 first-edition. Rough corners: `both.pt`, recomputed; they must reproduce `test-result.json`.
- 2nd edition: `refine_corner_561.refine_one`, started at the guess, on the cached windows. A corner whose guess is under 63 px from its window's edge, or for which no line is found, is declined.
- 1st edition: the corner U-Net (`corner-audit-325/model-v2/model.pt`) on a new 600 px window centred on the guess (R2 tiles only). Its own decline rule: the four cuts spread more than 3 px.
- Truth: the saved corner. Right = within 12 px (the limit used by the earlier corner tests).

## Rule, per edition
A sheet is *right* when all four corners are answered and right, *declined* when any corner is declined, *silently wrong* when all four are answered and any is over 12 px.
- PASS: right on at least 90% of sheets (2nd: 42 of 46; 1st: 25 of 27) and silently wrong on at most 5% (2nd: 2; 1st: 1).
- Otherwise FAIL. Scored once. A failed edition does not get a fresh run with this finder as it stands.

## Known before scoring
- The finder's test errors are known: all four corners were in reach on 45 of 46 and 23 of 27 sheets. The first edition can pass only if the U-Net recovers some corners more than 100 px off.
- Truth is the pipeline's own corner, and the second edition uses the same fine step for both, so this tests whether the result is reproduced, not whether it is accurate.
- The U-Net was trained on some first-edition sheets; the overlap with these 27 is reported.

Plumbing note: the first launch of d4c48d66 stopped at an import (no environment has both torch and requests), before any computation. The script was split into guess, fetch and score; method and rule unchanged.

## Result (scored once, script f880612e): PASS in both editions

| Edition | sheets | right | declined | silently wrong | corners right of answered | median / max px |
|---|---|---|---|---|---|---|
| 2nd | 46 | 43 (42 needed) | 1, Pursat (E) | 2 (2 allowed): Phong-Saly (W), Pho Binh Gia (W) | 180 of 183 | 0.02 / 19.6 |
| 1st | 27 | 26 (25 needed) | 1, Paksane (E) | 0 (1 allowed) | 107 of 107 | 0.25 / 1.3 |

- The two silently wrong sheets are 18-20 px off: the finer settled on another frame line near the guess ("nearest" choice, no clear colour difference). The second edition is at the limit on this count.
- All three first-edition corners 124-160 px off were recovered; the 390 px one was declined.
- The U-Net had trained on 14 of the 27 first-edition sheets. On the 13 it had not seen: 12 right.
- 2nd-edition truth comes from the same fine step, so near-zero errors mean the result is reproduced, not that it is that accurate.
- Tile requests: 7 (the rest were cached).
