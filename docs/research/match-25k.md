# Can matching check the 1:25,000 placements on the ground, without clicks? (rule, 15 December 2026, written before any match is computed)

**Why.** 21 fresh sheets are placed with right corners and values, but right frames cannot show a drawing that is off. Tuệ: try matching before clicking.

**Method, one setting, none tuned.** Ground grid of 20 m; the sheet on its printed corners plus the series shift (514 m E, 27 m N subtracted). Two witnesses, each the normalized correlation over shifts up to 2 km:
- **Water:** the scan's blueness against OpenStreetMap rivers, streams, canals (lines) and water surfaces (filled).
- **Slopes:** the scan's brownness (contours are dense on slopes) against the slope of the Copernicus GLO-30 height map.
Both sides are band-passed (Gaussian 40 m minus 300 m). **Joint** = the mean of the two correlation maps, over the whole sheet. It answers when its peak is at least 1.1 times the best value more than 300 m away
(the 1:100,000 rule); otherwise it abstains. Each witness alone is reported.

**Test on known sheets.** The 10 sheets with two or more blind ground points (8 December), one of them, Hoai Duc Phu (E), about 900 m off. Compared with the median offset of the sheet's points:
- **A.** answers on at least 7 of 10;
- **B.** at least 80% of the answers within 200 m of the clicked offset;
- **C.** no sheet that the clicks put within 300 m reads over 400 m, and Hoai Duc Phu (E), if answered, reads over 400 m.

**Then the 21 fresh placed sheets.** If A-C pass: report the matched offset of each; a sheet reading over 400 m goes to a person, and the rest count as checked by matching, not as measured. If not: the numbers are
shown as development, and the clicks are needed. Pictures: half-size scans from the tile host, about 300 requests.

**Limits.** 10 sheets is weak evidence (8 of 8 right would still allow 31% wrong). Rivers in the delta have moved since 1900-1930. Whole-sheet shifts only: local errors inside a sheet are not seen.

## Result (15 December 2026, scored once): the three marks are met, but one of them for a wrong reason

| Mark, 10 known sheets | Result |
|---|---|
| A. answers on at least 7 | 10: met |
| B. at least 80% within 200 m of the clicked offset | 8 of 10 (17-121 m): met, exactly at the mark |
| C. no near sheet read far; Hoai Duc Phu (E) read far | met as written (828 m), **but the premise looks false** |

**The two disagreements point at the clicks.** Looked at after the score, so this is an observation, not a test.
- *Nam Dinh (W):* water (ratio 4.0) and slopes (3.6) each put the sheet within 30 m of its place. Two of its three clicks are 1.2 and 1.8 km off in different directions, the third 9 m.
- *Hoai Duc Phu (E) 1911, so far called "about 900 m off":* water alone puts it in place (20 m, ratio 1.6), and drawn over the scan, today's West Lake and canals fall on the printed ones. Its three clicks read 77, 893 and
  1,210 m in different directions; the 893 m point sits on a river island. The joint reading of 828 m came from the slopes, which have nothing to hold on this flat sheet. So mark C was met by a false reading,
  and the sheet is probably right. The 8 December scores are not changed.

**The 21 fresh placed sheets:** 19 checked by matching (joint offset 0-234 m; 15 of them within 60 m); 2 go to a person, Cua Ba Lat (W) and Cua Thai Binh (E), with weak peaks (ratio 1.2). Both lie at river mouths, where the
coast has moved by kilometers. Looked at afterwards (`work/indochine-25k/match-two-stopped.jpg`), the inland bends and canals fall in place on both, so these look like false alarms.

**What it shows.** No sign of a misplaced sheet among the 21. With 0 bad in 19 the one-sided 95% bound is 15%, if the matching is right. The known set holds no sheet that is surely misplaced, so the test shows that matching agrees with good
sheets, not that it catches a bad one. Local errors inside a sheet stay unseen.
**Weak point:** flat sheets and coasts, where the joint peak is low (ratio 1.2-1.6); water alone would have done better there. Changing that needs fresh sheets.

**Cost.** 1,936 requests to the tile host, not the about 300 foreseen above: the half-size pictures needed the tiles of a finer level. No Worker requests.
