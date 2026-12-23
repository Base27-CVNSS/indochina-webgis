# The three 2nd-edition records left, placed by their degree lines (22 Dec 2026)

**Question.** Can Thakhek, Vientiane Ban Keun and Cao-Bang (W), 2nd edition (added among the 14 on 22 Dec, referred, the operator's answer did not settle them), be placed from their printed meridians and parallels, and do rivers and relief agree?

**Method.** As `degree-lines-12.md` (rule and accepting marks unchanged). Claude read the numbered lines on half-size pictures (`scripts/placement/three.py`); the fit follows the lines. Thakhek prints ticks and crosses every 0.1 grade, no lines: placed from its 11 ticks only, turn from the top edge of the frame (as Luân Châu). Check: the automatic measure (`auto-measure.md`, unchanged) on an annotation built from the fit with the series correction (`scripts/placement/measure3.py`). Pass: lines and rivers or relief within 200 m. Outputs: `work/placement/answers/degree-lines-3/`.

| Record | Fit | Against the print | Rivers and relief | Verdict |
|---|---|---|---|---|
| Cao-Bang (W) | accepted: 4 lines followed, median miss 9 m, 8.51 m per px (group 8.46) | within 0.23 km at three corners (prints 653 at the north: 53 km tall) | **measured: 92 m** (52 of 63 readings supported) | **placed** |
| Vientiane Ban Keun | accepted: 9 lines, every line left out predicted within 60 m | prints no km | not measured by the rule (29 of 64 supported); rivers alone 67 m; relief meaningless on the flood plain | lines pass; ground check weak |
| Thakhek | no lines; 11 ticks, worst 97 m off the fit; 52.3 × 50.2 km, as the 1st edition's lines | prints no km | not measured by the rule (15 of 31, one short); rivers alone 30 m, relief 181 m | ticks only; ground check weak |

Corners against the 1st-edition placements of the same names (frames read apart): 36–260 m.

**So what.** Cao-Bang (W) has two kinds of evidence and is placed with help (numbers read by an AI assistant, as the twelve). The other two rest on the print alone, with rivers in agreement but below the measure's own support rule. Not checked: the joins with neighbours. Development, not a test: the rule is the twelve's, the sheets were seen before.

## Content of the sheets around (22 Dec): declines both
The neighbour-join check needs standard cells and side strips, so it cannot take these special sizes. In its place, the automatic matcher of `auto-match.md` (settings and scale check frozen at its second test; 0 wrong accepts in 60 planted windows), against all placed sheets of run b within 25 km (`scripts/placement/match2.py`, then `fit2.py` in an environment with OpenCV, since `work/placement/.venv-match` no longer exists).
- Thakhek: 14 sheets around; 6 inliers, scale nonsense: **declined**, no match.
- Vientiane Ban Keun: 5 sheets around (most of it is flood plain); 12 inliers on a tenth of the sheet, scale right (8.5 m per px), the fit 70–670 m from the lines at the corners: **declined** (needs 30 inliers spread over 40%).

**Result.** Both stay **unresolved** under the decision rule: one sound source each (their own lines or ticks); rivers agree (30 m, 67 m) below the measure's support rule; the matcher declines. Count: 533 automatic + 45 with help = **578 of 580 placed, 2 unresolved** (Thakhek and Vientiane Ban Keun, 2nd edition). The paper gives their likely positions from the print.

## Against the 1st-edition twins (22 Dec)
Each 2nd-edition scan matched (same frozen matcher) against its 1st-edition twin drawn at the twin's published degree-line fit (confirmed by a look on 21 Dec) (`scripts/placement/twin_match.py`, fit in the OpenCV environment). Mark set before: accepted, and within 150 m of the degree lines at the four corners.
- **Vientiane Ban Keun:** accepted, 135 inliers over 92% × 79% of the sheet, median 50 m, scale 8.51/8.45 m per px; corners 43, 72, 64 and **167 m** from the lines. **Fails as written by 17 m at the SW corner.** Stays unresolved; the two fits agree closely.
- **Thakhek:** no match (6 inliers). The 1st edition is a different drawing (hachured relief, the Mekong as a broad band); the 2nd was redrawn, so content cannot be matched across them.

## The look (22 Dec, 17:23, `scripts/placement/degree_look3.py`, seed 20261225): the sitting does not count
Same page and rule as the twelve (look-12.md, second sitting). 10 pairs: the two sheets and 8 traps. Answers: Thakhek **same**, Vientiane Ban Keun **same**; traps 7 of 8 different, but **Song-Khone (W) was called same** (a trap: shown one cell off, beside Pha-Lane (W) and Muong Phalane (W)). By the rule a sitting with a trap called the same does not count, so the two answers are not used.
Tuệ's notes during the sitting: Thakhek is the same ground, the 1st edition draws more over the Mekong; Vientiane Ban Keun looks at an odd scale beside its twin.
**Result.** Thakhek and Vientiane Ban Keun (2nd edition) stay **unresolved**: 578 of 580 placed (533 automatic, 45 with help). Their likely positions (degree lines) are kept in `work/placement/answers/degree-lines-3/`.

## Second sitting (rule before it runs)
Tuệ: the trap was a misclick (the pair looked alike). The rule cannot tell a misclick from a misjudgement, so the first sitting stays void. One new sitting, written before it is drawn: seed 20261226, 8 new traps (none from the first sitting), same page and rule. If a trap is called the same again, both sheets stay unresolved for good; no third sitting. The paper reports that these two sheets were asked twice and why. Answers: `work/placement/answers/degree-look-3b/`.

### Second sitting: result (22 Dec): the sitting counts
0 of 8 traps called the same. Vientiane Ban Keun **same**, Thakhek **same**. Both are **placed with help** (degree lines read by an AI assistant, then a look), asked twice (first sitting void by a trap). Thakhek was shown beside today's relief and rivers, the weaker form of the look; it rests on 11 ticks, not lines.
**Count: 580 of 580 placed: 533 automatic, 47 with help.**
