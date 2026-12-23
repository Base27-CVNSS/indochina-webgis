# Can two automatic witnesses settle a doubtful click, with no new click? (rule, 15 December 2026, written before the run)

**Question.** A blind click says a spot is over 600 m off. Is the sheet wrong there, or the click?

**Witnesses**, each on a 12 km square centred on the click, searching 6 km, nothing tuned:
- **Rivers:** the sheet's blue lines against OpenStreetMap water (detail 2, blur 4, clear 1.1, as frozen).
- **Hills:** the sheet's brown minus blue lines against ridges and valleys of the Copernicus GLO-30 height map (the relief
  matcher's blurs in metres: 50, 100, 300; clear 1.1).
The two references are independent; the sheet's blue ink is used by both.

**Referee.** It speaks only when both witnesses answer and lie within 400 m of each other; its answer is their mean.
- **Click right:** the answer is within 400 m of the click's error. **Click wrong:** more than 600 m from it. Between: no
  verdict. One witness alone is reported, never a verdict.

**Marks**, on clicks that miss by 300 m or less in both editions (they cannot be far wrong unless by chance):
- **A.** The referee speaks on at least 40%.
- **B.** It calls at most 2% of those it speaks on "click wrong" (false accusation).
- **C.** With a wrong click planted on each (an error drawn from the real clicks over 600 m), it calls at least 95% of
  those it speaks on "click wrong", and none "click right".
If all pass, its verdicts on clicks over 600 m are used as stated evidence beside the scores. No score is replaced.

**Limits.** Development: these clicks have been studied. A square 12 km wide averages over a drawing that is wrong by
changing amounts, so "click wrong" is weaker on such sheets; the verdict is strongest where the answer is near zero.

## Result (15 December 2026, scored once; `river-check/referee.json`): fail, on coverage and by one on C

531 clicks; 326 within 300 m, 116 over 600 m.
- **A, fail:** it speaks on 77 of 326 good clicks (24%, 40% needed). The hills answer is often wrong alone (73 of 194).
- **B, pass:** no false accusation in 77.
- **C, fail by a hair:** 73 of 77 planted wrong clicks called wrong (94.8%, 95% needed), 4 "between", none called right.
- **Clicks over 600 m:** 17 right (all 2nd edition), 13 wrong (10 and 3), 86 no verdict (45 and 41).
- On 11 of the 13 it puts the sheet in place: An Diêm (W), Ban Mé Thuot (E), Gia Ray (E) (2.5 km click), Hai Phong (E),
  Luân Châu (E), Muong Khoua (W) (1.4 km), Pha Bo (E) (already confirmed by the person), Phong Thô (E); 1st edition
  Borikhane (E) (1.2 km), Hai-Phong (W), Paksé. The other two, Poste Deshayes (E) and Srépok (W), are badly drawn sheets,
  where a 12 km average may differ from the spot: not evidence against the click.
- It settles 10 of the 28 clicks doubted before (`river-wide.md`), and adds Luân Châu (E). 18 stay open.

By the rule the marks failed, so no score changes and no verdict is used as a test; the paper reports it as development.
**Correction:** "right about half the time" for the earlier click audit counted all its suspects, small errors included.
