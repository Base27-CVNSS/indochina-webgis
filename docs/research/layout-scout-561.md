# Layout scout for 2nd-edition sheets (series 561): pre-registered test

Written 2026-12-17, before any test overview was fetched or viewed.

## Question
Can a scout find each sheet's four neatline corners (not the outer decorative border, about 170 full-res px outside) from a 1024-px overview of the whole scan, close enough to start the full-resolution corner finder? The finder searches +-60 full-res px, so the scout must land within 60 px.

## Frozen method
Script: `scripts/indochine100k/layout_scout_561.py` (frozen in this commit).
1. Grey image, darkness = 255 - L.
2. Column profile = mean darkness over rows 20-80% of height; row profile = mean over columns 20-80% of width; smooth with a 3-px box.
3. The heavy outer border is the argmax of the profile inside a fixed window per side (overview px from the image edge): left 5-50, right 5-50, top 60-125, bottom 100-200.
4. Neatline = outer border moved inward by a fixed offset (overview px): left 33.5, right 35.0, top 36.0, bottom 33.0. These are medians over the 10 development sheets.
5. Corners = intersections of the four lines. Scale to full res = info.json width / overview width (1024).

Development (10 sheets, seed `random.Random(20261217)`): all 10 sheets had all corners within 26 px (median 13 px). Method frozen after this.

## Data
Truth = the pipeline's refined corners (`work/indochine-100k/grid-trial-561-refined.json`, rule "standard cell", sheet in `routing.json` placed). The 15 sheets used in another test are excluded. Eligible sheets: 281. Draw: eligible uuids sorted, shuffled with `random.Random(20261217)`; first 10 = development, next 30 = test (`work/indochine-100k/layout-scout-561/draw.json`).

Test set (30):
1. `5c36fcb3-3161-40b7-b3e5-d9762d5a485a` (Poste Maître (W))
2. `44aae444-8403-49a7-b5b6-e9657f90f7ad` (Cam Pha est (E))
3. `3b2b62bb-5557-477e-888f-bed1fa477fe2` (Than-Poun (W))
4. `ba67ffe5-1eb4-45fa-b7df-bea82197d78a` (Hanoi (W))
5. `8de9e954-dc8d-468f-8dca-bae49e0ef081` (Cam Ranh (E))
6. `22def28f-cd1b-4f6a-9019-63e703ab22d9` (Takeo (W))
7. `40648c8e-4104-499b-ab19-1d03882a316a` (Lao-Kay (W))
8. `543d4a4b-49f2-4648-80a8-1464284136cb` (Ban Keng Say (E))
9. `756df82a-ee3b-40c9-9e33-7973830c8f85` (Srépok (W))
10. `8a518936-b23a-4f7d-983e-a12288fd2ffa` (Muong Hùn Xiêng Hung (W))
11. `5e57bfba-6492-454e-ba58-54cb26dbd3e7` (Söng Cau (W))
12. `c19c68a6-5ce8-4b74-86ec-9272f0c98a21` (Phan Rang (E))
13. `9b6715c9-6c2d-4446-a0ba-f402ce1fa370` (Dalat (E))
14. `3a6fb0d4-3f91-4977-acd7-7f9889c840fe` (Gia Ray (W))
15. `b88f996a-4c14-4a61-b753-71a8b1a341b6` (Muong Het (E))
16. `02e923e5-efbb-4c55-bd67-962f7fae8e33` (Dak Sut (W))
17. `8e4520ca-5fd9-457b-9647-8a1f374d68ea` (Sam Teu (W))
18. `6c42c7e0-bfb6-45ea-a4a7-dbf507f2e229` (Lao-Bao (W))
19. `f1730eb8-f52f-483d-a00c-dc1d9e29e648` (Bong Son (W))
20. `7530d40e-cbb0-4521-b12a-c99acffec27d` (Nam Dinh (W))
21. `00fecb6f-b40f-4d54-b94b-27fcc0d5921c` (Phnom Penh (W))
22. `4020fa6b-0087-4512-8cae-862d95070785` (Ko Mayol (E))
23. `65559440-3d12-4cfe-9d52-9e872564f3bd` (Muong Ou Tay (W))
24. `a7f065d8-3c46-447c-a7fd-23e9455db6b4` (Pho Bình Gia (E))
25. `7e292f27-1cd0-404a-ae59-5258900d5d54` (Thanh-Ba (E))
26. `6b40af90-88e3-444c-b8c8-1757809bbdc7` (Khê Kiên (E))
27. `da274467-2985-43b4-a0ae-dc6f2b64ef4a` (Qui Nhon (W))
28. `e19e7743-f209-4947-a2d1-d40c3a11948d` (Muong Song Khone (W))
29. `f5f8e3ca-c814-4385-a0db-56fec17db2b0` (Cheo Reo (E))
30. `661ad123-b536-4d20-bd9d-ed80508a6670` (Phu Gia)

## Score
Per corner: distance in full-res px between the scaled scout corner and the truth corner.
- PASS: at least 29 of 30 sheets with all four corners within 60 px.
- KILL (drop the idea): fewer than 27 of 30.
- 27 or 28: neither pass nor kill (inconclusive).
Also reported: per-corner error median, 90th percentile, max. One scoring run, no changes after seeing results.


## Result (one run, frozen script, 2026-12-17)

Requests to iiif.maparchive.vn: 80 of 80 (40 overviews + 40 info.json).

| Sheet | uuid | NW | NE | SE | SW | all 4 within 60 |
|---|---|---|---|---|---|---|
| Poste Maître (W) | 5c36fcb3 | 9 | 17 | 9 | 4 | yes |
| Cam Pha est (E) | 44aae444 | 11 | 16 | 166 | 164 | NO |
| Than-Poun (W) | 3b2b62bb | 6 | 17 | 405 | 410 | NO |
| Hanoi (W) | ba67ffe5 | 16 | 8 | 1 | 10 | yes |
| Cam Ranh (E) | 8de9e954 | 32 | 374 | 334 | 27 | NO |
| Takeo (W) | 22def28f | 9 | 17 | 80 | 94 | NO |
| Lao-Kay (W) | 40648c8e | 16 | 14 | 166 | 175 | NO |
| Ban Keng Say (E) | 543d4a4b | 20 | 4 | 7 | 11 | yes |
| Srépok (W) | 756df82a | 5 | 13 | 11 | 4 | yes |
| Muong Hùn Xiêng Hung (W) | 8a518936 | 19 | 16 | 10 | 11 | yes |
| Söng Cau (W) | 5e57bfba | 11 | 19 | 17 | 8 | yes |
| Phan Rang (E) | c19c68a6 | 3 | 12 | 24 | 19 | yes |
| Dalat (E) | 9b6715c9 | 19 | 30 | 77 | 100 | NO |
| Gia Ray (W) | 3a6fb0d4 | 11 | 9 | 9 | 11 | yes |
| Muong Het (E) | b88f996a | 21 | 15 | 15 | 12 | yes |
| Dak Sut (W) | 02e923e5 | 2 | 18 | 24 | 23 | yes |
| Sam Teu (W) | 8e4520ca | 3 | 9 | 21 | 18 | yes |
| Lao-Bao (W) | 6c42c7e0 | 13 | 8 | 246 | 231 | NO |
| Bong Son (W) | f1730eb8 | 14 | 6 | 10 | 13 | yes |
| Nam Dinh (W) | 7530d40e | 18 | 14 | 18 | 5 | yes |
| Phnom Penh (W) | 00fecb6f | 18 | 14 | 511 | 495 | NO |
| Ko Mayol (E) | 4020fa6b | 12 | 14 | 12 | 12 | yes |
| Muong Ou Tay (W) | 65559440 | 13 | 7 | 166 | 169 | NO |
| Pho Bình Gia (E) | a7f065d8 | 12 | 3 | 412 | 403 | NO |
| Thanh-Ba (E) | 7e292f27 | 25 | 29 | 420 | 386 | NO |
| Khê Kiên (E) | 6b40af90 | 16 | 11 | 4 | 6 | yes |
| Qui Nhon (W) | da274467 | 50 | 58 | 43 | 42 | yes |
| Muong Song Khone (W) | e19e7743 | 9 | 16 | 227 | 235 | NO |
| Cheo Reo (E) | f5f8e3ca | 14 | 32 | 37 | 13 | yes |
| Phu Gia | 661ad123 | 10 | 8 | 5 | 10 | yes |

Sheets with all four corners within 60 px: **18 of 30**.
Per-corner error (full-res px): median 15.4, 90th percentile 232, max 511.

**Verdict: KILL** (18 of 30, below the 27 bar). The north corners and the west/east lines were good; every failing sheet failed on the bottom line (SE and SW, errors from 77 to 510 px; 12 of 12 failures), where the fixed bottom window picked a wrong line (inner neatline or legend rule, or missed the outer border). Per the pre-registration the method and bar were not changed after seeing this. Qualification: a different bottom-edge rule might work, but that would be a new pre-registered test on fresh sheets, not a rescue of this one.

Caveat: truth is the pipeline's own refined corners on placed sheets (standard cell), which agree with the operator's masks to a few px. The 10 development sheets all passed, so the test sheets show the fixed windows do not generalise across sheet layouts.
