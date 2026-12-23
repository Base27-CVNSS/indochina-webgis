# Error map, step 2: rivers on the 1st edition, hills as a second witness (rule, 15 December 2026, before the 1st-edition grid exists and before any hill score)

**Goal.** Find bad sheets without clicks, and send a person only the sheets the machine cannot settle.

**Readings.** `river_bend.one`, unchanged, on the 219 public 1st-edition sheets: every 6 km, a 12 km square matched to today's rivers and to the height map (6 km search). The 2nd edition
has both already (`bend/offsets.json`); its hill readings have not been scored against sheet errors.

**Why hills answered too little.** The referee needed both witnesses at the same spot. Here a reading counts as **supported** when at least two other readings within 9 km, of either kind and
on any sheet of the edition, lie within 500 m of it (the filter of `river_bend.field`, now for hills as well). A lone false match finds no support.

**Estimates of a sheet's error**, marks as in `error-map.md` (rank 0.4, area under curve 0.75, 15% closer than one value for the edition), each edition apart, same scored sheets:
- **R** rivers alone, median length (3 windows at least; else the edition's median).
- **H** hills alone, the same.
- **S** supported readings of both, median length (3 at least; else the edition's median).

**Triage, from S only, cut-offs fixed now:**
- **cleared:** at least 3 supported readings, at least half of the sheet's readings supported, median at most 300 m;
- **flagged:** at least 3 supported readings, median over 600 m;
- **to a person:** all others.
**Marks, both editions pooled:** at least half of the scored sheets cleared; at most 2% of the cleared over 600 m on the ground; at least half of the flagged over 600 m.
If all pass, the person's clicks can go to the third group plus a small random check of the cleared ones. If not, clearing without a click is not safe.

**Limits.** Development: rivers against these points were scored before on the 2nd edition. One try; no cut-off will be changed after the score.

## Result (15 December 2026, scored once): the safety mark fails, so no sheet is cleared without clicks

1st edition: 10,826 squares on 219 sheets, 5,283 river and 4,578 hill readings. (The first scoring call crashed while saving, on a number format, with nothing printed; that line alone was changed.)

| Estimate | 2nd: rank, area, gain | | 1st: rank, area, gain | |
|---|---|---|---|---|
| R rivers | 0.47, 0.81, 16% | pass | 0.45, 0.85, -19% | fail (gain) |
| H hills | 0.38, 0.69, 2% | fail | -0.07, 0.59, -468% | fail |
| **S supported readings of both** | **0.57, 0.85, 38%** | **pass** | 0.50, 0.89, -3% | fail (gain) |

Hills alone are poor, but as support they help in both editions. On the 1st edition S ranks sheets well but its meters are no closer than one value for all.
(R gains 16% here against 22% in `error-map.md`, because sheets without rivers now take the edition's median.)

| Triage, both editions | Public sheets | Scored | Over 600 m on the ground (95%) |
|---|---|---|---|
| Cleared | 401 (243 + 158) | 111 | 4: 3.6% (1.0-9.0) |
| To a person | 109 (56 + 53) | 35 | 5: 14% (5-30) |
| Flagged | 46 (38 + 8) | 9 | 5: 56% (21-86) |

Marks: half cleared, **met** (72%); cleared safe, **failed** (4, at most 2 allowed); flagged right, **met**.

**The four cleared sheets over 600 m:** Pha Bo (E), Gia Ray (E) (2nd), Borikhane (E), Pak-Hin-Boun (E) (1st). On three of them the operator had judged a click wrong the same
evening, before this run (`pick-three.md`). That does not rescue the mark: without those clicks three remain (Gia Ray (E) falls to 661 m and Borikhane (E) to 997 m; Pha Bo (E) to 310 m on one point).
Whether the map or the click is at fault there is open.

**Use.** (a) As a map (`error-map-2.png`), labeled "estimated". (b) To choose where to click: 10 of the 14 bad sheets lie in the 44 scored sheets not cleared. (c) Not to clear a sheet without any click.
The flagged group of the 1st edition (8 sheets) has 3 scored, 1 over 600 m: too few for a public warning.
