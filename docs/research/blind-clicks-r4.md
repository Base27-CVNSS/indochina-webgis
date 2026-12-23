# Blind corner clicks, round 4: the hard sheets (17 Dec; rules fixed before the draw)

**Why.** Round 3 drew no disputed sheet, so all four finders looked equal (`blind-clicks-r3.md`). Round 4 draws the sheets where they differ.
**Draw.** `CORNER_ROUND=4 corner_clicks_561.py draw`, seed 20261223: the **23 sheets** where the side finder and the saved corners differ by more than 12 px at some corner (`work/placement/looks/ref-vs-side-over12.json`), all four corners each, plus **5 control sheets** drawn at random from the 2nd-edition sheets that are not in rounds 1–3 and not disputed. 28 sheets, **112 windows**, shuffled, no repeats (click noise is known: 1.1 px median in round 3). A reduction from the "about 110 windows" of my earlier offer: 23 + 5, not 23 + 20.
**Window.** 480 px as before. On a corner where the saved and the side finder differ by over 12 px the window centre is the midpoint of the two, moved by up to 60 px; elsewhere the saved corner moved by up to 140 px. Where the two are more than about 360 px apart the true corner may fall outside the window; those corners are reported as "outside", not scored (Svay-Rieng (E) SE and SW are expected).
**Truth.** Tuệ's click on the thin inner frame line (the inner corner of the corner label box). Unfound corners are left out for every finder alike.
**Scored once, the four finders of round 3, same frozen files** (saved `dc134b8245bb`, version 2 `e8c3a092c053`, side `7efcb6697097`, unified `c867757e8d58`), on the corners with a click.
**Reported:** per finder, corners answered, within 12 px of the click, over 12 px, sheets with a corner over 12 px, median and p90; and, on the disputed corners only, how many each of saved and side got within 12 px.
**Pass (fixed now) for the side finder and for the unified network, each against version 2:** on the sheets with all four corners clicked, (i) it answers all four corners on at least as many sheets as version 2, **and** (ii) the number of sheets with a corner over 12 px is **less than** version 2's (fewer, not equal: this set is built to separate them). Both parts. A pass earns a test on the fresh run; the finder is not switched on this alone.
**Limits.** One reader; 23 disputed sheets; the disputed set was chosen by finder disagreement, so error rates here are not the corpus error rate.

## Result (20 Dec, scored once, `scripts/indochine100k/score_r4_finders.py`): unified network PASS, side finder FAIL

110 of 112 corners clicked; counts below are the 108 on the 27 sheets with all four.

| Finder | Answered | Within 12 px | Over 12 px | Sheets all four answered | Sheets with a corner over 12 px | Median / p90 px | Pass |
|---|---|---|---|---|---|---|---|
| Saved | 108 | 82 | 26 | 27 | 13 | 1.38 / 92.0 | |
| Version 2 | 78 | 74 | 4 | 13 | 3 | 1.22 / 2.2 | |
| Side | 95 | 85 | 10 | 21 | 9 | 2.41 / 5.7 | FAIL |
| Unified | 107 | 105 | 2 | 26 | 1 | 0.90 / 1.6 | **PASS** |

On the 32 disputed corners clicked, within 12 px: saved 10, version 2 18, side 22, unified 30.
By edge type (exploratory), right / wrong / declined: double (70 corners) version 2 37/4/29, unified 68/2/0;
single (32) both 31/0/1. One reader; hard sheets, so these are not corpus error rates. The pass earns a test on the fresh run only.
