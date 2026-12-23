# Print decides: place at the printed cell when print and catalogue disagree (rule written 16 Dec, before scoring)

**Question.** Route 0.7.1 sends a sheet to a person when the print vote names a cell other than the catalogue's (S19;
also S15/S7 where these fire). These are mostly catalogue errors. Can the machine place them at the printed cell instead?

**Rule P1 (applies to a sheet sent to a person in reference run `2026-12-16-corpus-o`).** Place it at the print-vote cell when
all of these hold:
1. no corner or frame signal: none of S3, S6, S10, S11b, S12, S14, S16 (an odd frame stays with a person);
2. the print vote gave an answer (the frozen vote rule: top cell has at least 2 labels on each axis and leads every other
   cell by at least 2 votes);
3. the answer differs from the catalogue cell (otherwise the sheet would not be here);
4. no other sheet of the same edition is placed, or catalogued, at that cell (the printed cell is free);
5. nothing else: no new threshold.

**Truth.** The operator's published position (live site, snapshot 15 Dec), turned into its grid cell; for the 2nd edition's
7 known misfiled sheets, also their recorded true cell. A sheet with no published position is reported, not scored.

**Score.** Per sheet: the print cell equals the true cell (right), differs (wrong), or no truth (unscored).
**Pass:** 0 wrong among the scored sheets, and at least 5 scored. One wrong sheet = fail: the rule is not used.
**Also reported, not scored:** how many sheets move from "to a person" to "placed"; that no placed sheet changes.

Scored once. If it fails, the sheets stay with a person and the paper reports the failure (Table S1).

## Result (scored once, 16 Dec)

Truth recipe checked first on sheets it does not score: the published position falls in the print-vote cell on 279 of
279 placed 2nd-edition and 102 of 102 placed 1st-edition sheets.

| Sheet | Signals | Print cell | Published cell | Cell free? | Outcome |
|---|---|---|---|---|---|
| Ya Li (E), 2nd | S19 | 962.5, 650 | 962.5, 650 | yes | right |
| Xieng - Khouang (W), 1st | S17, S19 | -300, 200 | -262.5, 200 | no | not eligible; print wrong |
| Pnom Koulen (E), 1st | S17, S19 | -187.5, -400 | -262.5, -400 | no | not eligible; print wrong |
| Vang - Vieng (W), Vang - Vieng (E), Phu - Diên (E), Kralanh (E), Xieng - Thouang (E), 1st | S17, S19 | – | no position in the 5 Dec snapshot | no | not eligible |

Every other sheet sent to a person had a corner or frame signal or no print answer.

**Verdict: failed.** One sheet scored (right); the rule asked for at least five. It would move one sheet (Ya Li (E)).
**Correction (same day).** The two "published cells" above are not the operator's: they come from the 26 Nov grade-line
placement (`indochine325_annotate.py`, method "printed-corners"), which very likely took its cell from the catalogue. So they
do not show the print vote was wrong. The verdict (failed: one eligible sheet) stands; the claim "print wrong" is withdrawn.
**What it shows.** The 1st-edition disagreements are swapped pairs: each sheet's printed cell is the other's catalogue cell,
and for the W/E halves the catalogue puts E west of W while the print puts them in order (Vang - Vieng W/E,
Xieng - Khouang W / "Xieng - Thouang" E, Pnom Koulen E / Kralanh E, Phu - Diên E with W). "Cell taken" blocked them all.
The room to place more is in the corners (about 41 sheets stop on corner or frame signals), not in the cell.

# Rule P2: print and twin agree (written 16 Dec, after P1 and after seeing the swapped pairs, before any twin score was read)

Tuệ: "if same cell we can check they're twin or not too". The 2nd-edition twin is a witness independent of the print.

**Rule P2.** A sheet sent to a person with S19 (print contradicts catalogue) and no corner or frame signal is placed at the
print-vote cell when the twin check (`twin-check-325.json`, frozen floor 0.0788) applied around the print cell would
confirm it: the print cell's score is at least the floor and beats every scored neighbour, with at least 5 neighbours
scored. A print cell outside the twin file's 3 x 3 candidates gets no verdict and stays with a person. "Cell taken" no
longer blocks a sheet whose taker is itself an S19 sheet that P2 moves away (a swap).

**Not a scored test:** there is no operator position for these sheets that is independent of the catalogue. Each sheet P2
would place is two independent witnesses agreeing (print vote and the twin's content) against the catalogue; Tuệ looks at
each once (a few sheets), and that look is the score. Pass: every look agrees. One disagreement: P2 is not used.

## P2 result (16 Dec)

| Sheet | Print cell vs catalogue | Twin score at print cell | at catalogue cell | P2 |
|---|---|---|---|---|
| Xieng - Khouang (W) | one cell west | 0.535 | 0.033 | place at print cell |
| Xieng - Thouang (E) | one cell east | 0.116 | 0.019 | place at print cell |
| Vang - Vieng (E) | one cell east | 0.543 | not scored | no: 2 neighbours scored, 5 required |
| Vang - Vieng (W), Phu - Diên (E) | one cell | not scored | – | no verdict |
| Pnom Koulen (E), Kralanh (E) | two cells apart | outside the 3 x 3 | – | no verdict |

P2 would place 2 sheets, the two halves of one swapped pair; it waits on Tuệ's look at both (the score).

## P2 score (16 Dec): passed, 2 of 2

Tuệ looked at both halves together on the site ("seems correct"). Their live positions (updated 7 Dec, 25 points each,
read from the site: `print_twin_p2_live.py`) are Xieng - Khouang (W) at -300, 200 and Xieng - Thouang (E) at -262.5, 200:
the print-vote and twin cells, not the catalogue's. The catalogue swapped the halves. Every look agrees: P2 may be used.
Small: two sheets, one pair. Note: the 5 Dec snapshot used as truth for P1 was out of date for these two; P1's verdict
(one eligible sheet) does not depend on it.
