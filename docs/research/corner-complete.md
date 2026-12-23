# Fourth corner from three: rule, fixed before the test (17 Dec)

**Why.** In `fresh-d`, 41 2nd-edition sheets go to a person for S3 (a corner declined). 15 lose one corner; the most common reason is "unstable (4 of 9 agree)".
**Rule.** When exactly one corner is declined and the other three passed their vote, the declined corner is set to the fourth corner of the parallelogram of the other three (e.g. NE = NW + SE − SW). No number is fitted. The sheet then goes on through the same checks (S10, S11b, S12, the cell vote, and S20 ticks); only S3 is lifted.
Sheets with 2 or more corners declined are not touched.
**Truth.** The saved corners of the reference run (`work/indochine-100k/corners-refined-all-561.json`, Tuệ-checked) mapped through the reference placement; error = ground distance between the completed corner and the saved one.
**Pass (fixed now).** Of the one-declined sheets that have a saved reference corner: completed corner within 100 m on at least 90%, and none worse than 500 m that S20 then passes (checked in the next run). The declined corner's own (unstable) answer is scored the same way, for information.
If it passes, it goes into the corner stage as a profile option and the next named run uses it (Tuệ's yes for the run).

## Result (17 Dec, scored once): FAIL
12 one-declined sheets have a saved reference corner. Completed corner within 100 m: **10 of 12 (83%; mark 90%)**; worst 148 m; none over 500 m.
Information: the declined corner's own unstable answer is within 100 m on 4 of 12 (worst 1.4 km), so completion beats it on 9 of 12. Not used; S3 stays. A second test would need new sheets (the 2nd edition has none left that are one-declined with a reference), so this line is closed for the 2nd edition.
