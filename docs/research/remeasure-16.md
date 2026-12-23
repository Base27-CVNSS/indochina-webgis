# Remeasure the 16 sheets over 600 m (rule, 21 December 2026, written before the run)

**Question.** On the 16 sheets of `score-live-2026-12-21.md` (last section), is the drawing off, or the click?

**Way 1, automatic.** `scripts/indochine100k/click_referee.py` needed rivers and hills to answer separately: it spoke on 24% of good clicks.
New: add the two match scores into one before looking for the peak, at each clicked point, search 6 km. Reuse its `match`, `hills` and
`river_check.on_ground`, `draw_lines`. Use the positions of run g (`points` in `journal/results_numbers.py`), not `live-compare/live.json` (old).
**Way 2, blind look.** Old sheet beside three unlabeled places (sheet's, clicked, decoy), read by someone who has not seen them; Tuệ has.

**Benchmark for way 1.** Points that miss by 300 m or less, on other sheets. Split by sheet into halves: choose window size and
peak ratio on one half, freeze and commit, score the other half once. The 16 sheets take no part in the choice.
Proposed marks, to be fixed before the run: answers on at least 40%; at most 2% of answers over 600 m from the click;
at least 95% of planted wrong clicks called wrong.
**If it fails:** report it and use no verdict. **Either way:** no click is dropped from the paper's score.
**Limit.** The good points lie on well-drawn sheets, so the benchmark is easier than the 16.

**Code** (merged 21 December, same answers): `work/placement/score/ground.py`; as first run: `scripts/placement/remeasure.py`, `far_look.py`, `far_dem.py` at commit `17272d46`.

## Way 1, fixed before the run (`score/ground.py match, tune, test`)
- Points: every blind point on the 566 sheets, at the positions of run g. The two match surfaces are put in standard deviations and added.
- Choices: window half-width 3, 4.5 or 6 km; rivers, hills or the sum; peak ratio 1.0 to 1.5 (63 settings).
- Sheets split in halves by seed 221, the 16 left out. On the first half take the setting with most answers among those with at most 2% false
  and at least 95% of plants called wrong. If none qualifies, stop: failed. The second half is scored once, with the marks above.
- Verdict on a point: measured shift within 400 m of the click's = the click is right; over 600 m = wrong; else between.

## Result of way 1 (21 December 2026, second half scored once): FAILS as written
Setting frozen on the first half: rivers alone, window half-width 6 km, peak ratio 1.15 (2 of 117 wrong there). Adding the hills made it worse.

| Second half, 209 good points | Got | Mark | |
|---|---|---|---|
| Answers | 140 (67%) | 40% | met |
| Wrong answers | 6 (4.3%) | 2% | **missed** |
| Planted wrong clicks called wrong | 134 (95.7%), none called right | 95% | met |

Where it answers, it lies a median of 96 m from the click (90%: 273 m). The six misses: Hon-Vat (1st), Kratié (W), Moung (W), Phnom Penh (E),
Prek Preas (W), Trapéang Chong (W). So no verdict is used and no score changes. What follows is a lead only.

**The 16 sheets (42 points; 26 answered: 13 with the click, 12 against, 1 between).** Lengths of the shift in m.
- *Same shift as the click, over 600 m (11 points, 6 sheets):* Chamnop (W) (3 of 3, within 90 m), Srépok (W) (2 of 3), Kratié (E) (2), Haute-Sé Kong (W) (2),
  Haute Sé Kong (E) (1), Poste Deshayes (E) (1: 4,980 v 5,011).
- *Rivers put the sheet near its place where the click was far:* Borikhane (E) (2 points: 150, 134), Gia Ray (E) (2: 95, 67), Pha Bo (E) (30), Pak-Hin-Boun (E) (268 v 1,398; 524 v 720).
- *Off, but not as the click says:* Ban Phone (E) (1,376 v 3,206). One point each on Haute Sé Kong (E), Poste Deshayes (E), Srépok (W) also differ.
- *No usable answer:* Ya Li, Bô - Kham, Kon - tum (E), Ban-Poung (E); Cheom Ksan (W) (6.6 km, not believable).
On the 257 planted wrong clicks "the same shift" never came up by chance, so agreement says more than disagreement.
**Not new evidence in full:** the river patches of the earlier warnings use the same rivers and scans.

**Way 2** not run: it needs a person who has not seen these points.

## Side by side look (21 December 2026; Claude's reading, answers known, not a test; `score/ground.py look`)
34 points over 600 m on the 16 sheets: today's rivers over the old map as placed, moved to the click, moved to the river match. Page (local):
`work/indochine-100k/remeasure/look/index.html`; numbers are its rows. This reading replaces the lead table above.
- **Click right, sheet off: 18** (4, 5, 7 probable, 9, 10, 15-17, 19 roughly, 22, 24-27, 29, 32, 33 roughly, 34).
- **Click wrong, sheet in place: 5** (2, 20, 28; 14 and 21 probable: a Mekong island tip, a road junction).
- **Click wrong, sheet off by another amount: 5** (11: 1.8 km, 12: 1.4 km, 23: 0.75 km, 30: 3.9 km, 31: about 4 km, probable).
- **Cannot tell: 6** (1, 3, 6, 8, 13, 18; mostly peaks).

By sheet: **off, 10** (Chamnop (W), Srépok (W), Kratié (E), Haute Sé Kong (E), Haute-Sé Kong (W), Poste Deshayes (E), Ya Li, Bô - Kham, Ban Phone (E),
Cheom Ksan (W) on one point); **probably off, 1** (Pak-Hin-Boun (E)); **in place where it can be seen, 4** (Gia Ray (E), Pha Bo (E), Borikhane (E), Ban-Poung (E));
**cannot tell, 1** (Kon - tum (E)). If the wrong clicks were put right, Gia Ray (E) and Pha Bo (E) would fall under 600 m: 9 of 119 random sheets, not 11.
Borikhane (E) stays over on its two peaks. Not applied: only far points were looked at, so it can only flatter the maps.

## The six that rivers could not settle, on the height map (21 December 2026; a look, answers known; `score/ground.py relief`)
Copernicus GLO-30 at the sheet's place and at the click, with real summits. Distances to neighboring peaks read by eye.
- **1 Borikhane (E): click wrong, in place.** Printed 1172; summit of 1177 m 100 m from the sheet's place, 1,234 m from the click.
- **3 Borikhane (E): click wrong, in place.** Summit 1132 m 204 m from the sheet's place; printed 998 and 1280 line up with 972 and 1229.
- **8 Pak-Hin-Boun (E): click wrong, in place.** Printed 887 falls on 886; ground at the place 818 m, printed 816; the click is on a summit of 890.
- **13 Ban-Poung (E): click right.** The named mountain stands on a plain (175 m) as placed, on the plateau's tip (509 m) at the click, 2.6 km off.
- **6 Kon - tum (E): not settled.** Printed 1333 falls on 1331, so that peak is in place; the road by the pass may be drawn about 1 km off.
- **18 Cheom Ksan (W): not settled,** flat ground.

**All 34 now (replaces the totals above): 19 clicks right; 13 wrong (8 sheet in place, 5 sheet off by another amount); 2 not settled.**
By sheet: **off, 10** (as above); **part off, part in place, 3** (Ban-Poung (E): mountain 2.6 km off, Mekong in place; Pak-Hin-Boun (E): mountains in
place, river junction about 700 m off; Kon - tum (E)); **in place, 3** (Borikhane (E), Gia Ray (E), Pha Bo (E)).
With the wrong clicks put right, those three and Pak-Hin-Boun (E) fall under 600 m: **7 of 119 random sheets, not 11.** Not applied, for the same reason.
Lead: a printed summit height against the height map is a sharp check, with no click. Not tested.
