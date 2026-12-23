# A spread sample of the sheets the machine does not clear (rule, 21 December 2026, before the draw)

**Question.** What share of the sheets that rivers and relief do not clear is over 600 m on the ground, without clicking them all? A measurement, not a test: no pass mark.

**Why a sample.** On 335 measured sheets, a sheet with a bad measured neighbour within 60 km was bad in 41 of 93, one without in 16 of 223 (part of this is that earlier tests chose neighbours of bad sheets).
Neighbours' shifts do not agree (they would help 122 of 316), so a neighbour says "look here", never "move it by this much". Among cleared sheets neighbours say nothing (0 of 17 against 10 of 208).

**Pool.** Sheets not cleared, or with no reading, that no blind test has shown. Those shown before and not scored are listed apart: they could not be measured.
**The 24.** Sorted by what the machine says, edge type, latitude band (13, 16, 20 N) and longitude; every k-th sheet from a random start, seed `spread1:draw`. Each sheet has the same chance.
**The neighbours.** When the 24 are done: for each sheet over 600 m, every sheet of the pool in the same edition within 60 km; and theirs, if bad, until none is.
**The sitting.** As in `blind-test-cleared.md`, on the positions of run g; 5 repeats, void if more than 1 lies over 500 m from its first click. No spares: a sheet that cannot be scored is reported.

**Reported.**
- Share over 600 m among the 24 only, with its interval, as clicked, and again with sheets that could not be scored counted as bad. This is the figure for the pool.
- The neighbours apart. They are chosen because they lie near bad sheets, so they never enter the share.
- Every sheet of the pool not measured gets the label "not checked", with the pool's share; no sheet gets an error from its neighbour.

**Weak points.** With 24 sheets a share near one third has an interval of about 16 to 55%. One operator. The page grows when a bad sheet is found, which tells the operator so.

## Result (21 December 2026; clicks committed before the score, scored once)
| The 24 | |
|---|---|
| Scored | 21; 3 could not be measured (Hon - Dau (E), Phong - Thô (W), Kompong Sralao (W)) |
| Median error | 220 m (150-244) |
| Over 600 m | **2 of 21: 10% (1-30)**; 5 of 24 if the three were bad |
| Repeats | 30, 39, 73, 127 m: valid (4 came, not 5) |
| Neighbours added | none: neither bad sheet has one left in the pool |

- **Trapéang Chong (E)**, single: 414, 672, 742 m.
- **Haut - Donnaï**, 1st edition, odd edge (75 x 50 km), placed with typed numbers: 6.1 and 12.7 km. Looked at after the score, answer known: the placement is right. The 2nd edition's two half-sheets
  of the same ground lie on the same cell and their rivers fall on today's; the 1st edition draws the Đồng Nai too far south, by about 1.5 to 2.5 km upstream (a dashed line in blank ground) and 3.4 to 6.2 km further down (read off a 2 km grid; first written as 4 to 6 km, by eye). The exact click on the
  dashed river (12.7 km) may be on another bend. Picture (local): `work/indochine-100k/blind-spread/look/haut-donnai-two-editions.jpg`.

**What it says.** Earlier tests put the share among sheets not cleared at 35% ("cannot tell") and 79% ("off"). Those tests took suspected sheets first. Among the ones left over it is about 10%, near that of all random sheets.
So the machine's "cannot tell" is mostly just that: no answer, not a sign of a bad sheet. Unmeasured sheets of the pool are labelled "not checked; about 1 in 10 over 600 m (1-30%)".
