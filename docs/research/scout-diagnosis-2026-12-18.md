# Would a scout (preprocessing) help the corner finder? Diagnosis of the 41 declined sheets (18 Dec 2026)

Question: is the corner finder declined because it is shown the wrong thing (a scout could fix) or because it is unsure (a scout cannot)?
Idea gate: bet = placement paper (455 line without a person). Smallest test = read the finder's own reason for each declined corner (saved file `corners-refined-all-561.json`, field `why`), no compute. Kill = fewer than a third of the 41 sheets are "input wrong".

## Answer
- 41 sheets (2nd edition) have at least one corner declined: 80 corners. Per sheet: 1 corner 15, 2 corners 14, 3 corners 11, 4 corners 1. Corner: NW 27, NE 25, SW 17, SE 11.
- Reason: **"unstable (k of 9 starts agree)" 69 corners (35 sheets)**; "only n starts found a line" 11 corners (6 sheets, 5 with only that reason). Agreement counts for the unstable ones: mostly 4 of 9 (44), 2 of 9 (13).
- Reading: in 35 of 41 sheets the finder found frame lines but the nine starts disagree where they cross. That is finder uncertainty. At most 6 of 41 (15%) can be "no line seen" (input could be wrong).
- **Kill rule met (15% < one third): no scout for the corner finder.** Remaining routes: a second witness for the corner (A hide-one passed, S3-only killed, `clean-b-fixes-rules-2026-12-18.md`), or a person clicks the declined corner.
