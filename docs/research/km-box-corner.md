# The km box as a second witness of the corner (double sheets, 20 Dec 2026)

**Idea (Tuệ, 20 Dec).** On a double sheet the map's corner is the inner corner of the box that holds the two km numbers. So the box gives the corner without any corner finder.
**Use.** A check of the finder's corner, not a new finder: agree, accept; disagree, a person.

## Rule (written before building)
- **Where.** The 600 px window around the rough corner (module `cut`). The answers of both corner finders, the cell and the catalogue are not used.
- **How.** The text reader reads the window as it is and turned upright. In each, texts that are a km value (`corner_km.km`, no leading zero, wider than tall). Of all pairs of one upright and one turned number,
  the closest two, at most 200 px apart, are the box's. The frame's level line is the first dark line past the upright number, towards the map; its upright line the first past the turned number. A dark line: dark on at
  least 70% of the number's length, at most 60 px away. Their crossing is the corner. Anything missing: no answer.
- **Built on** 10 double sheets drawn at random (seed 20261223) among those never clicked.
- **Test, scored once:** every corner of a double sheet that Tuệ clicked in rounds 1 to 4. Agreement is 12 px, the line used in all rounds.
  1. *Is it right?* PASS when at least 95% of the corners it answers are within 12 px of the click.
  2. *Does it catch a wrong finder?* Real mistakes are the test: corners where the saved set or the line finder is over 12 px from the click. PASS when the box disagrees (over 12 px) on at least 90% of those where it answers.
  3. *Does it cry wolf?* Of the network's corners within 12 px of the click, the share where the box disagrees: at most 5%.
  Coverage (corners answered) is reported, with no line.
- **Limits.** One reader (Tuệ). Round 4 was drawn where finders disagree, so error rates are not the corpus's.

## Result (20 Dec, scored once): PASS on all three
129 clicked corners on 34 double sheets; the box answers 102 (79%).
1. *Right:* 102 of 102 within 12 px of the click, median 0.8 px.
2. *Catches a wrong finder:* the saved set and the line finder have 30 wrong corners (26 places); the box answers 27 and disagrees on all 27.
3. *Cries wolf:* on 0 of the 102 right network corners.

**What it does not show.** The network finder has two wrong corners among the clicks, both on Phsar Oudong (E); the box gives no answer there, so it has not yet caught a mistake of the network.
The clicks followed the same definition (inner corner of the km box), so this tests finding that corner, not where the map should begin.

**All 120 double sheets built so far (not a test).** It answers 390 of 480 corners (81%) in 625 s. Four or three corners on 101 sheets, none on 4.
It disagrees with the network at 4 corners, on 4 sheets: Bac-Ninh (W) SE 15 px, Bai-Thuong (W) NE 16, Bac-Kan (W) NW 14, Ron (W) NW 49. All 4 already go to a person by another check; no placed sheet is contradicted.
