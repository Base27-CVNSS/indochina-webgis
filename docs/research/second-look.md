# A second look for one bad corner (rule, 21 Dec 2026, before the code)

Tuệ, 21 Dec: work on corners for the 14 sheets. Looked at first (Claude, one reader): on Kralanh (W), Tchépone (W), Stung-Treng (W), Hanoi (W), Phan-Thiet (E) and Haut-Donnaï three corners are right and the fourth is plain to see on the scan, but the finder's window was in the wrong place or its answer was declined. These six gave the idea, so they are not a test of it.

**Idea.** `frame-fix.md` failed because three corners place the fourth only within about 200 m. Here they only say *where to look*; the sheet's own corner finder then *measures* the corner in a window there.

**When:** a corner was declined, or the four corners are not a rectangle (`shape`). For each corner k in turn:
1. The other three were all accepted by the finder, meet at a right angle within 0.5 degrees, and at least one side has the length of a cell in a measured scan group (range +1%).
2. The finder (the same one that read the sheet: network or lines) reads a 600 px window centred where the three put k.
3. The reading is accepted by the finder's own rule, lies within **30 px** of that place (frames warp by up to 23 px), and the four corners then pass `shape`.

**Taken only if exactly one k passes.** Otherwise nothing changes. The judge then decides as always. Saved tiles only.

**Test** (sheets placed in run d with four accepted corners): one corner per sheet, drawn with seed 20261237, is moved 300 to 900 px in a random direction, and the rule runs on the result.
- **Put back** within 12 px (100 m) of the accepted corner: at least **90%**.
- **Wrong** (another corner moved, or put back more than 12 px off): at most **0.5%**. Over that: killed.
- Weak side: the same finder made the accepted corners, so this tests the search, not the finder's truth; that rests on the 99% against the reference.

**Then** the 27 sheets whose corners are not a rectangle. Every change is looked at on the scan, and a sheet that becomes placed is reported with its distance to the reference where there is one. Stepped frames have no corner where the three point: any answer there is a fault to report.

## Result (21 Dec): passed, in both run scripts
- **Test: met.** 515 of 517 put back (99.6%), 2 declined, 0 wrong.
- **The 27 sheets:** 11 get a corner measured again; Claude looked at all 11 on the scan, each on the printed corner. The stepped frames got an answer only at a corner that is there (Vang-Vieng (W), both lists).
- **Run e, then f** (f is e with the picture cut again at the new corner, so its numbers can be read; same decisions): **523 of 566 placed** (single 222, double 300, odd 1). New: Ya Li, Phan-Thiet (E), Tchépone (W), Son-Tây (E), Hanoi (W), Vang Vieng (W) (2nd). No other decision differs from run d. Four have a reference: 4.7, 29.6, 57.5, 87.8 m. On the other two the name, the printed km and the catalogue agree.
- Ya Li and Son-Tây (E) were placed with help before: with help 27, left 16.
- Weak side: the idea came from six of these sheets, so only the test on the placed sheets is a test.

## The typed numbers again, on the right corners (rule, before it is run)
`left-25-help.md`, group D: numbers typed by Tuệ (with the second read's corrections) take the place of the reader's and the judge runs again. Stung-Treng (W), Haut-Donnaï and Vang-Vieng (W) (1st) had wrong corners then. The same is done now on run f's corners. Placed: counts as with help. Not placed but with a claim: to a look.
The earlier look at Tourane (E) showed the claim built on a misread (500 for 300, 200 km off), first in a list of equals: that look is void. A look now shows the claim that most numbers and the title agree with.

## The typed numbers: result (21 Dec)
**Stung-Treng (W)** (0, -400 to -350; catalogue, title, km and shape agree) and **Haut-Donnaï** (150 to 225, -600 to -550; title, km and shape agree; no catalogue cell): **placed with help**. Vang-Vieng (W): only the margin.

## Two looks (rule, before the draw)
- **Vang-Vieng (W)** (1st) shown at -375 to -337.5, 200 to 250: the claim that the title agrees with.
- **Tourane (E)** shown at 262.5 to 300, -150 to -100. The SE corner prints **50 K** where the sheet needs 150: its top edge is 100 and it is 50 km tall. Seen on the scan by Claude: a mapmaker's error, not a misread. This is the catalogue's cell, the title's place, and the hole between its placed neighbours; the run could not claim it, since two of its four numbers were wrong (500 read for 300, 50 printed for 150).
- Kralanh (W) is **not** asked again: it was shown in the right cell and the answer was "can't tell".
- Eight traps, new ones; the sitting counts if none is called *same*. Same: placed with help. Else: stays.

## Two looks: result (21 Dec, answers committed before the score)
The sitting counts: 0 of 8 traps called *same* (7 different, 1 can't tell). **Vang-Vieng (W) and Tourane (E): same, both placed with help.**

**Count: 523 without a person, 31 with help, 12 left (554 of 566 placed).** Left: Ron (W), Ban Sot (E), Quang Ngai, Kompong Thom (W), Vientiane Ban Keun, Thakhek, Cao-Bang (W), Cao-Bang (E), Bac-Kan (W), Than-Poun (W), Luân Châu, Kralanh (W).

## Accuracy over all 523 (21 Dec, `score/full_run.py` on run f over run a)
Checked first on runs a and b: it gives their known 476 and 477 of 481.

| | Within 100 m | Over |
|---|---|---|
| Reference as at the run | **481 of 485 (99.2%)**: single 213 of 213, double 267 of 271, odd 1 of 1 | Phan-Rang (W), Phat-Diêm (E), Thanh-Hoa (W), Pak-Hin-Boun (E) |
| With the blind fixes of `reference-check-2026-12-21.md` | 484 of 485 (99.8%) | Pak-Hin-Boun (E), 114 m |

38 placed sheets have no reference. **Planted errors on the 523** (`score/planted.py`): wrong catalogue 0 of 7,322 taken; wrong print 14 of 7,322, on 11 sheets (double 13, odd 1); moved corners 8,368 of 8,368 and wrong sizes 2,615 of 2,615 caught.

**The 31 with help** (`runs/modules-2026-12-21-f/with-help.tsv`): 16 of the 18 with a reference within 100 m. Phan-Rang (E): the print says 654.5, the reference took 650. **Plaine des Jarres (E): a real error, new.** It prints 225K at both east corners; the reader took the SE one for 226, so the sheet lies 1,012 m too far west. The look said *same*, rightly: it sees the cell, not metres. No frame among the 523 sits about 1 km off a cell line. Not repaired: that needs a rule and a test first.
