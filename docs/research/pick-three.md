# Wrong click or wrong map? Pick one of three places (rule, 15 December 2026, written before the draw)

**Question.** A blind click puts a spot 1.5 km or more from where the sheet places it. Was the click on the wrong feature? There is no second person,
so this asks the same operator a different, easier question: not "find it" but "which of these three is it".

**Each item.** The old sheet with the spot ringed, and three round views of today's map, 2.4 km across, in random order, unlabelled:
the **sheet's place**, the **clicked place**, and a **decoy** as far from the sheet's place as the click, in a random direction at least 60 degrees
away from it. Each view is shifted by up to 250 m at random, so that nothing sits exactly in the middle. Answer: 1, 2, 3 or cannot tell.

**Sample, 60 items.** 40 far points (miss at least 1.5 km, so the click's place cannot show in the sheet's view): all from the targeted
test, then those behind the paper's accuracy table (random order), then the other blind tests. 20 **controls** with a known answer: points that miss by 150 m or
less, one per sheet, on sheets with no far point in the draw; their two wrong views lie at distances drawn from the far points. Seed "pick3".
The page does not say which items are controls.

**Marks, on the controls.** At least 18 of 20 answered; at least 90% of the answered right. If either fails, no verdict on any far point is used.
Far points: **sheet's place picked = click wrong; clicked place picked = click stands; decoy or cannot tell = open.** If decoys take more than 10% of
the far answers, the verdicts are not used either.

**Use.** Development evidence, reported beside the scores. No point is dropped and no score changes; the accuracy table gets one more line, "without clicks
judged wrong", labelled as judged by the same operator.

**Limits.** One operator, who may remember a spot. Controls are features that were found well, so they are probably easier than far points, and
the pass rate on them is an upper guide. The clicked place was chosen because something there looked right, so it is a harder rival than a decoy. "Click wrong" does
not show that the sheet is right to better than about 1.4 km.

## Result (15 December, scored once; `work/indochine-100k/pick-three/score.json`): both marks pass, verdicts used

60 picks in 6 minutes (median 4 s each). **Controls: 20 of 20 answered, all right.** Decoys: 2 of 37 answered far points.

| Far points (40 of the 68 that miss by at least 1.5 km) | Points |
|---|---|
| Clicked place picked again: click stands | 27 |
| Sheet's place picked: click wrong | 8 |
| Open (2 decoys, 3 cannot tell) | 5 |

**Click wrong:** Kas Moul, Russey Chrum (W) (the 6.2 km point), Pha Bo (E), Borikhane (E), Tây Ninh (E), Phan-Thiet (W), Hai Phong (E), Gia Ray (E).

**Accuracy without those 8 clicks** (development, judged by the same operator; estimator of `blind-test-targeted.md`; `pick_three_after.py`):

| Edition | As scored | Without clicks judged wrong |
|---|---|---|
| 1st | 141 m; 6.1% over 600 m | 142 m; 6.1% |
| 2nd | 186 m; 16.3% over 600 m | 186 m; 16.0% |

Only clicks that missed by a lot were examined, so this line can only flatter the maps. It still hardly moves.

**Against the rivers-and-hills referee** (it speaks on 11 of the 40, and is independent of the operator):
- It puts the **sheet in place** on 7: the operator picked the sheet's place on 3 (Pha Bo (E), Hai Phong (E), Gia Ray (E)) and the clicked place
  again on 4 (Hai-Phong (W) and Paksé, 1st edition; Phong Thô (E) and Muong Son (E), 2nd).
- It puts the **sheet 3-5 km off** on 4 (Poste Deshayes (E) twice, Poste Deshayes (W), Srépok (W)): the operator picked the clicked place on 3 and could not tell on 1.

**What it shows.** Most far clicks are not slips: shown the sheet's place beside the clicked one, the operator chooses the clicked one again.
That is not proof that the sheet is wrong. On 4 of the 7 spots where two other witnesses put the sheet in place, the operator still picked the clicked place, so a look-alike
can win twice. The controls cannot show this, since their wrong views were random places, not look-alikes. Perfect controls therefore overstate how far "click stands" can be trusted.
**For the paper:** the far points stay in the scores; the error cannot be divided between map and operator; the accuracy figures do not depend on the 8 clicks judged wrong.
