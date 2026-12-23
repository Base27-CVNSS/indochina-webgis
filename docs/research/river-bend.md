# Can the badly drawn sheets be bent onto today's rivers? (rule, 15 December 2026, written before the run)

**Why.** Matched in a 12 km square centred on a click, rivers agreed within 300 m with 30 of the 56 far 2nd-edition clicks
they answered (`click-referee.md`, seen after the fact). `river-wide.md` failed with nine fixed windows.

**Fit, with no click used.** All 337 public 2nd-edition sheets. Every 6 km inside each frame, a 12 km square is matched
to today's rivers and to the relief, as in the click referee (6 km search, clear 1.1).
- A river offset is kept if at least 2 other offsets (river or relief, any sheet) within 9 km agree with it within 500 m.
- **One field for the whole map**, a function of the ground position, so two sheets that meet on an edge move together and
  no join opens: Gaussian mean of the kept offsets (sigma 4 km) with a pull to zero (weight 0.3).
- Corrections under 300 m are not applied, over 600 m fully, smoothly between: the check is too coarse for small errors.

**Score:** every blind click, as made. Sheet error = median of its points, 2 or more. *Bad* = over 600 m now; *good* = 300 m
or less now.
**Marks, all needed**
- **A.** On the bad sheets, the median sheet error at least halves.
- **B.** At least half of the bad sheets come under 600 m.
- **C.** Of the good sheets, at most 5% get worse by more than 100 m, and none goes over 600 m.
- **D.** The bend never folds or tears the drawing: local area change between 0.5 and 2 on at least 99% of sheet ground.
**Beside:** the same without the doubted clicks; the random samples; how many sheets change; warned sheets not reached.

**Limits.** Development: the clicks were compared with these rivers before, so a pass needs a fresh blind test before any
public sheet changes. A bent sheet no longer shows where rivers have moved. Nothing is moved by this run.

## Result (15 December 2026, scored once; `river-check/bend/score.json`): pass on all four marks, development

| | Now | Bent |
|---|---|---|
| Bad sheets (24): median | 1,258 m | 371 m (A) |
| ... under 600 m | 0 | 16 (B) |
| Good sheets (49): worse by over 100 m / over 600 m | | 2 (4.1%) / 0 (C) |
| Area change within 0.5-2 | | 99.9% (D) |
| All 87 clicked sheets: median, over 600 m | 263 m, 24 | 208 m, 8 |
| Random samples only (49): median, over 600 m | 199 m, 6 | 194 m, 4 |

- 9,805 river offsets, 8,630 kept. 113 sheets change somewhere, 32 over more than half their ground. 47 of the 117 warned
  sheets are not touched.
- Without the doubted clicks: bad 22, median 1,216 -> 264 m, 16 fixed.
- Got worse: Siem Reap (W) 278 -> 452 m, Bo Kham (E) 110 -> 318 m.
- **Why this is not yet proof.** The idea came from these clicks; most bad sheets were picked for clicking because they were
  suspected, partly by the same rivers; many clicks may sit on rivers. On the random samples the gain is small.
- **Next.** A blind test on changed sheets never clicked, with points away from rivers. No public sheet changes before it.

**Fresh blind test, same day: FAIL** (`blind-test-bend.md`): 18 of 23 sheets closer, but four good sheets broken. No sheet is bent.
