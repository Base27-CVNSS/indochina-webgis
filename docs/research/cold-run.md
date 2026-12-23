# Can one command redo every sheet from the scans? (rule, 15 December 2026, written before the run)

**Why.** Tuệ: run both series at once, so the code is shown to be automatic. `verify --all` passes, but in the reference run every stage was a cache hit: it shows that saved
results are unchanged and that the decisions repeat, not that the reading can be done again.

**Run.** `vma-place run --corpus indochine`: the 2nd and 1st edition of the 1:100,000 and the 30 fresh 1:25,000 sheets, in a copy of the project. In the copy every output of every stage and every stage
cache entry is deleted first. Network off; the real project folders are write-protected. No person, no edit between stages. A crash is fixed only if it is a missing file, path or order fault, is listed below, and the run starts again from nothing.

**Kept, and named as such:** scans and crops; trained weights; the catalogue; the answers the operator typed (23 sheets placed from them); texts read earlier on a Colab GPU (1st-edition margins and corner values, 1:25,000 corner values), because this Mac has no such GPU.

**Marks.** (a) the command ends by itself; (b) each map set's `routing.json` equals the reference (`2026-12-15-corpus-k`; `tonkin-25k/2026-12-15-fresh2`) byte for byte. If bytes differ: the number of sheets whose outcome changes (0 for a pass)
and the largest move of a placed corner (at most 1 m for a pass) are reported, and (b) is called "same result, not same bytes".

**What a pass shows:** the code repeats its own result without a person. It does not show that the result is right (that is the blind tests' job) or that it works on a new series.

## Result (16 December 2026)

**Both marks met, but the list of what was kept, above, was incomplete.** The run started from no stage output and no stage cache, and ended by itself after 2 h 27 min on a laptop, on about one processor core.

| Map set | Placed | Reference | Outcome changed | `routing.json` |
|---|---|---|---|---|
| 2nd edition | 311 | 311 | 0 | same bytes |
| 1st edition | 188 | 188 | 0 | same bytes |
| 1:25,000, fresh sheets | 21 | 21 | 0 | same bytes |

Of 15 files between stages compared, 13 have the same bytes. `margin-reads-561.json` and `scout-cards-561.json` do not: the saved copies came from an older script, and no placement changes.
The sandbox refused a write to the project folder and a network call.

**Kept but not listed in the rule** (found afterwards, from each stage's record of the files it read):
1. **2nd edition, first corner reading.** The four corners of each sheet came from a detector run in September and October, saved one file per sheet. The run redoes only the refinement, which moves a corner by a median of 3.8 px (90% within 9.8, at most 39).
   That detector's code holds notes on single sheets, written while it was built. For at least 27 of the 311 placed sheets they told it where to look for a frame line. Its cached image strips have been deleted, so a rerun needs the tile host.
2. **1st edition, corner windows** are cut around the published corner (`rough-corner-325.md`).
3. Pictures derived from the scans and the elevation model for the relief and twin steps.
4. Files read only to score or describe (hand points, blind clicks, the older relief reading, the older margin verdict). With the differences from the operator's placements blanked, no flag changes.

**Faults the saved results had hidden.** The first attempts crashed. No rule, cut-off or model changed.
1. The pipeline took fingerprints of its own outputs before they existed.
2. The twin check needs 1st-edition corners, cells and typed scores, but ran before the 1st edition.
3. The 2nd-edition flagger reads, for its score only, a comparison that a later stage wrote.
4. 1st-edition margin fetching needs the corners, but ran before the corner stage.
(The script that empties the copy also deleted the Colab margin texts, which the rule keeps. They were put back.)
A resumed pass then reached the end with the same results. The run reported here started again from nothing.

**So it shows:** from saved first corners, one command repeats every decision on 596 scans (348, 218 and 30) with nobody present. **It does not show** a run from the bare scan, that the results are right, or that it works on a new series.
