# The operator's blind points against the automatic check (21 December 2026, development)

**Question.** Where both speak, do the operator's points and the check by rivers and relief give the same offset, and which of the far points are doubtful?
**Answer.** They agree on near points. Of the far points with a firm automatic answer, under half agree. The far sheets with a single edge are mostly backed; none with a double edge is.
**So what.** No score is changed. The far points in dispute need a second look, best by a second operator.

**How.** `scripts/indochine100k/manual_vs_auto.py`. Both offsets are placed minus ground, on the positions of 15 December, on which the check was made. Automatic answer at a point: median of the same sheet's supported readings within 9 km, at least 2; firm when half lie within 200 m of it. Agree: the two offsets within 600 m of each other, direction included. The cut-offs were chosen here, on seen data.

| | Points | Agree within 600 m |
|---|---|---|
| All blind points on public sheets | 987 | |
| with a firm answer | 773 | 88% |
| ... operator up to 600 m | 640 | 97% |
| ... operator over 600 m | 133 | 44% (59 points); with the answers shuffled between points, 4% within 300 m against 38% |

By edge, points over 600 m: single 57 agree, 36 disputed, 36 without a firm answer; double 2, 38 and 37; odd 0, 0 and 4.

**The 67 sheets over 600 m.** Backed (at least one far point agrees): 32, all with a single edge. Disputed (a far point where the check reads up to 600 m, none backed): 13. No firm or clear answer: 20. No reading on the sheet's position: 2 (drafts).
Without the disputed points, 9 of the 67 would fall to 600 m or less: Muong-Tè (E), Gia Ray (E), Pha Bo (E), An Diêm (E), Muong Khoua (W), Bô-Kham, Hon Quan (E), Trapéang Chong (E), Pak-Hin-Boun (E). This is a one-sided count: it drops only far points.

**Look (by Claude, answers known).** 16 of the 55 far points where the check reads up to 300 m, at random, the sheet beside modern water at both positions: on 6 the water fits the check's position (Hai-Phong (W), Bac-Ninh (E), Borikhane (E), Hai Phong (E) 2nd, Gia Ray (E), Muong-Tè (E); operator 2.1-8.1 km), on none does it clearly fit the operator's; 10 cannot be told from water alone.

**Limits.** The nine far sheets that were placed and cleared automatically are disputed partly by construction: the check cleared them because it read them near. Both sides use rivers, so they are not fully independent. The check can miss a local fault inside 9 km. Where it reads far and the operator near (17 of 640 points), it is probably the check that is wrong.

**Decision (Tuệ, 21 December 2026):** no more blind sittings. The comparison is reported in the paper (Discussion, Supplement S17); the scores stand.
