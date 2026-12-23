# Can the river check, searching further, measure each part of a sheet? (rule, 15 December 2026, written before the run)

**Question.** The check searches 2 km. Blind clicks put parts of some sheets 2-5 km off. If it searched 6 km, would the
answer of a window (one ninth of the sheet) match the blind click inside that window? Only then could a sheet be moved, or
bent part by part, by its rivers.

**Run.** Every live 2nd-edition sheet with blind clicks. Frozen settings (detail 2, blur 4, clear 1.1); only the search
radius changes, 2 km and 6 km. Each click is compared with the window it falls in. No cut-off is tuned.

**Marks, for 6 km**
- **A.** Of clicks that miss by over 600 m whose window answers, at least 60% of answers lie within 300 m of the click.
- **B.** Of clicks that miss by 300 m or less whose window answers, at most 10% of answers say over 600 m.
- **C.** Of clicks that miss by over 600 m, the window answers for at least half.

All three are needed before any sheet is bent by its rivers, even as a trial.

**Limits.** Development: these sheets were clicked and studied before. A click can itself be wrong, which counts against
the check. Nothing is moved.

## Result (15 December 2026, scored once; `river-check/wide.json`): fail, mark A

90 sheets, 263 clicks.

| | 2 km (as used) | 6 km |
|---|---|---|
| Clicks over 600 m: window answers | 56 of 72 | 55 of 72 (C, pass) |
| ... and agrees with the click within 300 m | 27 of 56 | 27 of 55, 49% (A, 60% needed: **fail**) |
| Clicks within 300 m: window answers | 121 of 140 | 111 of 140 |
| ... and says over 600 m (false alarm) | 12 of 121 | 5 of 111 (B, pass) |

- **No sheet is bent or moved by its rivers.** The wider search finds no more of the large errors; it only removes false
  alarms (12 to 5). The 2 km setting stays.
- **Srépok (E): the drawing is wrong, by changing amounts.** Looked at by the assistant with the clicks drawn on
  (`overlays/Sr-pok-E.jpg`): the Srépok nearly meets today's river at some bends and lies over 1 km off between them; the
  southern rivers lie 3 km or more too far west. The clicks fit. One shift cannot correct it.
- **Looked at after the score: some large misses are probably wrong clicks.** For 14 of the 55, on 13 sheets, the river in
  the same window says the sheet is in place (within 300 m). Three were looked at with the rivers drawn on: An Diêm (W)
  (5.9 km), Muong Khoua (W) (1.4 km) and Gia Ray (E) (1.3 and 2.5 km); today's rivers follow the drawn ones beside the
  click. Pha Bo (E) (3.9 km) was already confirmed as a wrong match by the person. The other 14 disagree in another way.
- **Not a filter.** An earlier test of this kind of suspicion was right about half the time, so no score is changed.
- **What rests on doubted clicks:** Gia Ray (E), the only surveyed sheet over 600 m in the random samples (1 of 33), and
  its live position warning, whose only reason is those clicks.
