# B1: cut the tick strips at the run's own corners, not at the old rough frame (rule written 18 Dec 2026, before any number)

Tuệ, 18 Dec: "b" (improve the tick check, category B of `clean-b-failures-2026-12-18.md`).

## What was found (diagnosis, not a result)
`scripts/indochine100k/harvest_all_ticks.py` cuts each side's tick strip with `ig.frame_strip(base, side, rough, ...)`, where `rough = ig.frame(base, W, H)` is the **old rough-frame finder**, not the run's corners. The saved corners (the bare ones) only give the position **along** the side. On Muong-Te (W) the old finder puts the top edge at y = 2,311 (alternative 488); the corner finder puts it at 635-665, and the margin is there. The strip was cut from inside the map: 8 of 8 longitude targets "no tick found". Across all 38 "too few ticks" sheets 36 lack longitude ticks and the harvest logged "no tick found" 6.4 times a sheet (1.7 on passing sheets).
So part of category B is a **cut position fault**, not missing print. (A second reason also exists: these sheets print a longitude label only every 20 minutes. Not part of this test.)

## Change (B1)
Build `rough` from the saved corners of the sheet: `L` = mean x of NW and SW, `R` = mean x of NE and SE, `T` = mean y of NW and NE, `B` = mean y of SW and SE. Nothing else changes: same reader (v3, frozen), same band (+521 m / -33 m, half-width 150 m, frozen in `tick-frame-check.md`), same gate. Switch: env `HARVEST_FRAME=corners` (default stays the old finder, so nothing existing moves); output to a separate folder (`HARVEST_OUT`).

## Test (saved files plus tile requests from the tile host; no model training)
Sheets: the 65 2nd-edition sheets with S20 "too few ticks" (38) or "outside" (27) in `clean-b`, and as a control the 30 sheets drawn at random (seed 20261218) from the S20 "pass" sheets. Re-harvest at the corners, read with the frozen tick reader, recompute S20 with the frozen band and rule.
Scored against `corpus-o` as in `clean-b-fixes-rules-2026-12-18.md` (D <= 100 m = right).

- **Pass (all three):**
  1. at least half of the 38 "too few" sheets become "pass";
  2. of the sheets that become "pass" and have a reference, **0 wrong** (at least 15 of them);
  3. of the 30 control sheets, **at most 1** leaves "pass".
- **Kill:** any sheet that becomes "pass" with D > 100 m and was "outside" before (the fix would pass a frame the ticks had rightly refused), or 3 or more controls leave "pass".
- Else: reported, not adopted.
- The 27 "outside" sheets are reported on their own: how many change, in which direction, whether each is right by D. They are not part of the pass rule.

## Limits
- The test sheets are the sheets whose failure showed the fault, so this is a **repair check**, not an independent validation; the control sheets and the kill rule guard the other direction.
- Adopting B1 changes step (e) of the clean run, so it needs a new named run (about 2-3 h of stages) and Tuệ's yes.

## Feasibility trial (18 Dec, one sheet, development sheet, not a test under the rule)
`HARVEST_FRAME=corners` on Muong-Te (W) alone (switch added to `harvest_all_ticks.py`, default unchanged): longitude targets cropped **8 of 8** (before: "no tick found" 8 of 8); latitude unchanged (10 of 10). 55 tile requests, all from `tiles.maparchive.vn`. Output in `work/indochine-100k/tick-harvest-b1-trial/` (outside the repo, in the fresh copy). The test on 65 + 30 sheets would cost about 5,000-8,000 tile requests (the 30-sheet band run cost 2,495) and about 25 minutes of reader and check; it waits on Tuệ's yes.

## Result (18 Dec, 95 sheets, rule above applied as written)
Harvest at the corners: 4,345 tile requests (tile host only), 1,451 crops, frozen reader v3 accepted 831, frozen S20 band and rule, label finder second look as in the clean run. Scored with `scripts/placement/clean_b_fix_tests.py`'s `D` (trial vs `corpus-o`, 100 m = right).

| Group | n | Before to after |
|---|---|---|
| "too few ticks" | 38 | 13 pass, 8 outside, 17 still too few |
| "outside" | 27 | 3 pass, 2 too few, 22 outside |
| control (passed before) | 30 | 29 pass, 1 outside (Dong-Van (W), D = 229 m: a right catch) |

- Pass 1 (at least half of 38 to pass, i.e. 19): **13, not met.**
- Pass 2 (0 wrong among new passes, at least 15 with a reference): **0 wrong, but only 12 have a reference** (D 0 to 7 m; Cam Pha ouest (W) has none). Not met on the count.
- Pass 3 (controls leaving pass at most 1): met (1).
- Kill: no "outside" sheet passes with D > 100 m (the 3 that pass: D 0 m, 74 m, no reference); fewer than 3 controls change. **Not reached.**
- Verdict by the rule: **not adopted (between pass and kill).** Counting only what the rule scores, 12 of 12 newly passed sheets are right, and 8 sheets moved from "too few" to "outside", two of them (Muong-Te (W) 110 m, Ban-Calan (W) 112 m) with a reference that disagrees by more than 100 m, so the check is acting as a witness, not a rubber stamp.
- Effect if adopted: about +15 sheets past S20 (16 pass, 1 control lost). Other signals may still send some to a person. Even all of them would give about 431, short of 455.
- Reading: the cut position was a real fault, fixing it recovers about 40% of the "too few" group, the other 60% still lack readable labelled ticks (the 20-minute print spacing is untouched; the bar-division reader is the next step for those 17).
