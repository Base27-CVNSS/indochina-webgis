# Twelve sheets by eye: does the sheet lie where its print says? (rule written before the clicks, 21 Dec 2026)

**Question.** The one decision (`general-structure.md`) leaves 11 print-first sheets to a person, because only their margin says where they lie. Phu-Gia it places, on two numbers and a title. Does the map itself show the claimed place?

**The page** (`scripts/placement/look_place.py`). One question at a time: the sheet's map without its margin, beside four pictures. Which shows the same ground, at least in part? Keys 1 to 4, 0 for none of them, u for cannot tell. Nothing says which place is claimed.
- The right picture is a placed sheet of the **other list** that covers the claimed place (10 sheets). Cap Pak-Loung and Soukhouma have none: there it is relief and rivers of today.
- The other three are places near it that do not touch the claimed one. The catalogue's cell is one of them where it says another place and a placed sheet covers it.
- **Four traps:** placed sheets whose right picture is left out. The answer should be 0.

**Rule.**
1. The sitting counts if no trap is matched to a picture. One matched trap: say so, and ask again with new traps. Two or more: the answers are not used.
2. A sheet whose claimed place is picked is **placed with help**, and counted apart from the 517.
3. Another place picked, or none: the sheet stays with a person, and its claim is looked into.
4. Cannot tell: it stays with a person.
5. Phu-Gia: if its place is not picked, it comes out of the 517.

**What it cannot show.** It tells one cell from its neighbours, not metres. The picture from the other list was placed by the same program: the look shows that the two sheets draw the same ground, not that the ground is right.

## Result, 21 Dec 2026: the sitting does not count
16 answers in 3 minutes of looking. **Three of the four traps were matched to a picture** (Lao-Kay (E), Kompong-Cham (E), Gia Ray (E)); the fourth was "cannot tell". By rule 1 the answers are not used: **none of the 11 is placed with help, and the count stays 517.** Rule 5 is not applied either: Phu-Gia stays in the 517, unchecked.

**Were the traps fair?** Yes: no option shares ground with its sheet. All three picks are the sheet next door, east or west. The page let a person choose the most likely map, and could not tell a match from a guess.

**Seen, not counted.** Of the 12 sheets asked, the claimed place was picked on 11 (one, Xieng-Khouang (W), after a changed answer) and Hon-Gio was "cannot tell". No other place was picked. That speaks for the claims, but this sitting was not set up to count it, and the rule is not changed after the answers.

**Next, if asked again:** the person proves the match by clicking the same two points on both maps. The two places must then agree on the ground. A guess cannot pass. New traps, and the limit in metres written first.

## Second sitting: two maps in step (rule written before the clicks, 21 Dec 2026)

**Why again.** Tuệ: the pictures were small and it was hard to find anything. The first page asked for a search over four maps. This one asks for none.

**The page** (`scripts/placement/look_pair.py`). The sheet on the left; on the right, what lies at the place it is said to be. Both are drawn on the same ground grid, and zoom and move together, with a cross on the same point of each. Is it the same ground? y, n, or u for cannot tell.
- The right side is the other list's placed sheets, joined where more than one covers the place. For Cap Pak-Loung and Soukhouma it is today's relief and rivers.
- **Eight traps** among 20: placed sheets shown with the ground one cell away. Two of them are with relief.

**Rule.**
1. The sitting counts if no trap is called the same. One: ask again with new traps. Two or more: the answers are not used, and this way of asking is dropped.
2. *Same*: the sheet is **placed with help**, counted apart from the 517.
3. *Different*: it stays with a person, and its claim is looked into. Phu-Gia then comes out of the 517.
4. *Cannot tell*: it stays with a person. Phu-Gia stays in the 517, marked unchecked.

**What it cannot show.** The same 12 sheets were asked once before, and Tuệ was told that 11 claimed places had been picked: not fully blind. The traps are new sheets, so they still test whether a wrong place is seen.

### Result, 21 Dec 2026: the sitting counts
20 answers, 202 seconds in all.

| | Same | Different | Cannot tell |
|---|---|---|---|
| 12 sheets | **12** | 0 | 0 |
| 8 traps | 0 | 6 | 2 |

- **The 11 print-first sheets are placed with help.** They are counted apart from the 517: 517 without a person, 11 more with one look each (median 6 s).
- **Phu-Gia stays in the 517,** now looked at.

**How far this goes.** None of 8 traps taken still allows a true rate of up to 31% (95%, one-sided). The two traps with relief were "cannot tell", not "different", so the look at Cap Pak-Loung and Soukhouma has passed a weaker test than the other ten. The 12 sheets had been asked once before. It tells the right cell from the one beside it, not metres.

**Not done:** the answers are kept in `work/placement/answers/looks-2026-12-21-b/`; the sheet record (`vma_place/record.py`) does not read them yet and still lists these 11 as needing a look.
