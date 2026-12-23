# The survey's origin, measured again on sheets this fit has not used (rule, 20 Dec 2026, before any fit)

**Why.** The paper's second error, a wrong origin, rests on relief matched on 125 sheets, 79 single and 46 double. We use one correction (514 m east, 27 m south) for every sheet. Does it hold on the double sheets built last, which were not in that measurement? And how small an origin error can relief catch?

**Sheets.** The 182 double sheets placed from their own print; of these the 58 with relief of 700 m or more inside the frame, the same limit as before (`work/placement/inputs/origin-relief-sheets.json`). Positions are the survey's own, without the correction.

**Method.** The fit of `terrain_pool_561.py` / `grid_terrain_561.py`, nothing changed: scan at 1/3, brown less blue ink against the height model's ridges less valleys, search about 2 km each way, accepted only if it beats 24 moved copies of the height model. The estimate is the median of the accepted sheets. Script: `work/placement/score/origin_relief.py`. Saved tiles only.

## Test A: is it the same origin?
- **Pass:** at least 30 sheets accepted; the median lies within 100 m of (514 east, 27 south); and the whole 95% interval (5,000 resamples of sheets) lies within 150 m of it.
- **Kill:** the median is more than 200 m away. Then one correction does not serve both types, and the double sheets need their own.
- Anything else: unclear; report the numbers.

## Test B: how many sheets does it take to catch a wrong origin?
Moving a sheet by 300 m moves the answer by 300 m, so one planted sheet proves nothing. What counts is the alarm: take n sheets, take the median of their offsets, and raise the alarm if it lies more than T(n) from the correction in use.
- **T(n) is set on the 125 old fits only:** the 95th percentile of that distance over 4,000 random draws of n sheets, for n = 1, 5, 10, 20, 40.
- **Scored on the new sheets:** share of 4,000 draws that raise the alarm with no error planted (false alarm), and with 50, 100, 200, 300 and 500 m planted in a random direction.
- **Pass:** with n = 20, false alarms in at most 10% of draws, and 200 m caught in at least 95%.
- **Kill:** with n = 20, 500 m caught in less than 95%.
- The table is reported whatever the verdict.

## What we already know (so this is not blind)
- Coarser hill windows on these sheets, at their live positions, gave a median of about 30 m east and 30 m north left over (`ground-evidence-look.md`). So test A is likely to pass. Its worth is a repeat with a fixed method on other drawings.
- The blind clicks on double sheets agree with the same correction within about 60 m.
- Many of these sheets lie on the same ground as sheets of the first measurement. The drawing is new to the fit; the hills are not.
- Hilly sheets only. The deltas are not tested here.

**Trial first:** one sheet of the old set must give its old answer again, and one new sheet is timed. The trial row is kept and counts. Once the rest is run, it is scored once.

## Trial (20 Dec)
- Old sheet Nong-Het (W): the same answer to the last digit (514.3 east, 46.1 south).
- New sheet `0823467d`: accepted, 626 m east, 74 m south, correlation 0.085 against 0.017 for the best moved copy. 25 s and 2.7 GB of memory.
- One repair before that fit: the first call stopped on a missing tile fingerprint, with nothing fitted. Method and marks unchanged.

## Result (20 Dec, all 58 fitted, scored once)
**Test A: PASS.** 56 of 58 accepted. Median 523 m east (511 to 541) and 56 m south (44 to 74): 30 m from the correction in use, far corner of the interval 54 m. One accepted sheet lies over 250 m from it (`30905575`, 284 m). The two not accepted (`14b5e9c9`, `8d96b643`) had no clear peak.

**Test B: UNCLEAR.** The alarm catches 200 m every time with 5 sheets or more, but with 20 sheets it also rings with nothing planted in 31% of draws (10% allowed).

| Sheets | Alarm over | Nothing planted | 50 m | 100 m | 200 m | 300 m | 500 m |
|---|---|---|---|---|---|---|---|
| 1 | 970 m | 0% | 0 | 0 | 0 | 0 | 0 |
| 5 | 95 m | 2% | 14 | 62 | 100 | 100 | 100 |
| 10 | 56 m | 14% | 55 | 96 | 100 | 100 | 100 |
| 20 | 37 m | 31% | 75 | 100 | 100 | 100 | 100 |
| 40 | 26 m | 77% | 89 | 100 | 100 | 100 | 100 |

**Why B is unclear.** The alarm level was set on the old sheets, around a correction measured on those same sheets. The new ones sit 30 m away from it, so a level of 37 m or less rings on that difference. The rule assumed one exact shift for every group; groups differ by about 30 m.
**What may be said.** A single sheet cannot show a wrong origin of up to 500 m by this alarm. Five sheets caught 200 m in every draw, with 2% false alarms: seen in the table after the score, so a lead and not a passed test.

**North and south disagree.** Relief puts the double sheets about 29 m too far north after the correction; the blind clicks put them about 53 m too far south (`ground-evidence-look.md`). The two witnesses differ by about 80 m, under 1 mm on paper. We do not tune the correction on either.
