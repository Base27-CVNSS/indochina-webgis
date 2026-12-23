# The last 37 sheets the machine does not clear (rule, 21 December 2026, before the draw)

**Why.** The paper's design from here on: the machine reads and checks every sheet, and a person sees only the sheets that fail the read or the check. The check is the rule of `error-map-2.md`, unchanged.
Of the sheets that fail it, 37 have never been shown on a blind page. This sitting shows them all, so that lane is complete.

**What it is.** A measurement of every sheet left, not a sample and not a test: no pass mark. It does not make the check safe; that rests on `blind-test-cleared.md` (2 of 60, unclear).

**Sheets.** The `reserve` of `work/indochine-100k/blind-spread/draw.json`: the pool of 61 less the 24 already drawn. Order at random, seed `rest1:order`.
**The sitting.** As in `blind-sample-spread.md`: positions of run g, today's map moved at random for each point, up to 3 points a sheet, stopping at 2 when both lie on the same side of 600 m; 5 repeats, void if more than 1 lies over 500 m from its first click. No spares, no neighbours added (none are left).

**Reported.** Sheets over 600 m, as clicked; the median; sheets that could not be scored, by name. The 566 are then counted again with `ground_566.py`: the lane "failed the check" has no estimate left in it, only sheets measured and sheets that could not be measured.
The 14 sheets of the lane tried before without two points are not shown again.

**Weak points.** One operator, who knows that every sheet here failed the check, so may expect bad ones. A wrong match can still make a good sheet look bad: far sheets go to the second operator first.

## Result (21 December 2026, clicks committed at `a9a4fe49` before scoring, scored once)
Counts: 1 of 5 repeats over 500 m (71, 183, 40, 32 m and 4.3 km; one allowed). All 37 sheets scored, median 220 m (172–289).
**5 of 37 over 600 m (14%, 5–29):** Sambor (W), Kompong Som (W), Dong-Hoi (E), Bi-Nhi (W), Hon Quan (E). On all five the points disagree with each other, so a wrong match is possible.
The 566 now: 394 measured, 67 over 600 m; 22 could not be measured; 150 not examined, all cleared by the check, about 5 of them expected over 600 m (0–17). Typical 179 m (168–186); about 72 of 566, one in eight.
Every sheet that the check did not clear has been examined: 57 of 152 measured are over 600 m, against 10 of 242 cleared ones.
