# Does the relief pull-out cause the large errors? (23 Dec 2026)

**Question → Answer.** Are the sheets over 600 m off because contours are pulled out badly? No. Are the unmeasured ones? Partly.

`ext.py` reads relief again on the final positions, same matcher, with another extraction (`soft`: local darkness, not blue, not black) or with four fifths of the brown pixels thrown away (`thin`). Its marks are in its first lines, written before any reading. `score.py` puts the new relief readings in place of the old, sheet by sheet; the neighbors keep their old readings. `pts.py` draws random points to judge by eye (one judge, Claude, before opening `key.json`; `labels.json`). The point pictures are not kept here: they are cut from third-party scans.

| Test | Mark | Result |
|---|---|---|
| A. 31 sheets over 600 m, soft, relief alone | 90% of those answering stay over | 25 of 27: met |
| B. 40 good sheets, thin, full rule | at most 2 over 600 m | 0: met (by relief alone 3 of 34) |
| C. 40 good sheets, soft, full rule | at most 2 over 600 m | 0: met |
| 107 unmeasured, soft | reported | 25 measurable, 3 of them over 600 m |

Soft is not better overall: 5 of the 40 good and 6 of the 31 far sheets are no longer measurable with it.
By eye: 35 of 54 picked points are relief, 16 not, 3 unclear; of 23 clear relief lines (drawn from soft's own pixels) 5 were caught.

Run from the repo root with the PYTHONPATH of `final-measure/chain.py` plus `work/placement/score/final-measure`: `ext.py` (about 8 min), then `score.py`.
