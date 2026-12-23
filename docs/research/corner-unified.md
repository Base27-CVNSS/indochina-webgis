# One corner network for both editions

**Question.** Can one corner network, the same for both editions, replace the two fine steps (the 2nd-edition line
finder and the 1st-edition corner U-Net) without placing fewer sheets or more wrong ones?

**Why.** Two different fine steps for one job is a sign of history, not design (Tuệ, 17 Dec). The rough finder is
already one model for both editions. The whole-side rule finder (`side-finder.md`) failed; most of its misses were the
wrong line of a double frame, which a network can learn from examples.

## What it does (fixed before training)
Script: `scripts/indochine100k/corner_unified.py`.
1. **Windows:** the 600 px windows cut around the five-fold rough guesses (`corner-finder/fresh/`, 2,264), flipped so
   the map lies to the lower right. No fetching.
2. **Network:** the 1st-edition corner U-Net unchanged in design and training settings (`corner_model_325.py`:
   384 px cuts, heat map, 60 epochs, same augmentation), started from scratch.
3. **Labels (training only):** 2nd edition, the current refined corners except declined ones; 1st edition, the v2 U-Net
   corner where it answered, else the live placement corner. A label that falls outside the window is left out.
4. **Five folds:** the rough finder's folds (`folds/rough-corners.json`). Each fold's model predicts only its own
   sheets, so every corner comes from a model that never saw that sheet. Seed 20261217 + fold.
5. **Answer or decline:** four cuts around the window centre; if they spread more than 3 px, recentre on their answer
   and ask once more; still over 3 px → declined. A sheet with any declined corner goes to a person.
6. Trained on Colab (T4), as the rough finder's folds were.

**Change on 17 Dec, after training started and before any score:** the first run was too slow (about 70 s an
epoch, image changes done one picture at a time on the CPU). It was stopped at fold 0 epoch 50, with nothing saved
and nothing scored. Tuệ asked for faster loading. The image changes (contrast, brightness, colour, blur) now run on
the GPU in batches with the same kinds of change and the same ranges; the model, labels, folds, seeds, epochs and
test are unchanged. All five folds are trained afresh with this version.

## Test (fixed before training, scored once)
Yardstick: the same corners version 2 was scored on (`corners_fresh2.py`). A sheet is **same** if all four corners
are within 12 px, **differs** if all four are given and one is further, **declined** otherwise.
Bar = version 2 (`fresh-run.md`): 2nd edition 298 same / 9 differ / 41 declined; 1st edition 197 / 3 / 12.

- **PASS** (one finder for both editions): for each edition, at least as many same sheets as version 2, and no more
  differ sheets than version 2 plus 2.
- **PASS for one edition only:** not a unified finder; reported, version 2 kept.
- **FAIL:** version 2 kept.

If it passes: the side finder is added as a second witness on its answers (Tuệ, 17 Dec: "then 3"), under its own rule,
and the unified finder goes into a new named fresh run.

Limits: development: every sheet has been seen and the labels come partly from the finders being replaced, so
"same" measures agreement with them. The fresh run judges placement.

## Result (17 Dec, scored once): FAIL, version 2 kept
Five folds trained on Colab T4 with GPU image changes (about 53 min a fold, no errors); `corner-finder/unified/preds.json`, `result.json`.

| Edition | same | differs | declined | no current corner | Bar (version 2) |
|---|---|---|---|---|---|
| 2nd | **327** | 17 | 4 | 0 | 298 / 9 / 41 |
| 1st | 187 | 12 | 10 | 9 | 197 / 3 / 12 |

- 2nd edition: more sheets the same (+29) and far fewer declines, but 17 differ against a limit of 11: not met.
- 1st edition: fewer the same (187 against 197) and 12 differ against a limit of 5: not met.
So the one network for both editions does not pass, for either edition. Version 2 stays. The side finder as a second witness ("then 3") was conditional on a pass and is not started.
Reading: the unified network answers far more often (it declines 4 2nd-edition sheets where version 2 declined 41) but is wrong more often; its spread test is too loose for this network. A stricter spread would trade answers for fewer silent errors, but it would have to be set on held-out folds, not on this score.

## Stricter decline rule (rule, 20 Dec, written before this was scored)
Saved predictions only, no training. A sheet is answered when all four corners have spread <= s and heat height >= h, and its
opposite sides and diagonals agree within the pipeline's existing S10 limit (0.45%, not chosen here). s and h are chosen on
four folds and applied to the fifth: the pair with the most "same" sheets among those whose "differs" count is at most
version 2's share for that edition (2nd 9/348, 1st 3/212); ties go to the fewer differs. Grid: s in 3, 1.5, 1, 0.5, 0.2,
0.1, 0.05, 0.02, 0.01; h in 0, 0.9, 0.99, 0.995, 0.998, 0.999. Same bar as above. Both finders are also reported with the
sides check, so the comparison is like for like. Limit: these counts were seen once before; development only.

### Result (20 Dec): stricter cut-offs FAIL; the sides check alone helps
| Network answers | 2nd same / differs / declined | 1st same / differs / declined |
|---|---|---|
| as on 17 Dec | 327 / 16 / 4 (1 no ref) | 187 / 12 / 10 (9 no ref) |
| plus sides check | 323 / 13 / 12 | 183 / 8 / 19 (8 no ref) |
| strict (cut-offs from four folds) | 212 / 10 / 126 | 162 / 4 / 45 (7 no ref) |
| bar (version 2) | 298 / 9 / 41 | 197 / 3 / 12 |

(The script counts 2nd-edition labels without declined corners, so one sheet moves from "differs" to "no ref".)

**Looked at after scoring (not blind, one reader, both answers drawn on the window):** the worst corner of each of the 21 sheets that
still differ with the sides check. 2nd edition: the network's corner is the right one on 13 of 13. 1st edition: on 6 of 8 (the
reference right on Thakhek SE and, less surely, Pho Binh Gia (W) SE). Most "differs" are errors in the saved reference
(`corners-refined-all-561.json`: outer thick line, label box, next line). The frozen verdict of 17 Dec stands. The independent
judge is blind-click round 4 (`blind-clicks-r4.md`): drawn and cropped, never clicked, 112 windows.

### The same by edge type (20 Dec; split by edge type from here on, not by edition: Tuệ)
Unsure sheets typed by eye; the one bare sheet (Ban Sot (E)) declined by both. Network = 17 Dec answers plus the sides check.
| Edge | Sheets | Finder | same | differs | declined | no ref |
|---|---|---|---|---|---|---|
| single | 228 | current (version 2) | 221 | 1 | 6 | 0 |
| single | 228 | one network | 223 | 1 | 4 | 0 |
| double | 337 | current (version 2) | 274 | 11 | 46 | 6 |
| double | 337 | one network | 283 | 20 | 26 | 8 |

Of the network's differing sheets, looked at (not blind): single 1 of 1 right, double 18 of 20 right. The current finder's 11 double
"differs" have not been looked at, so the two cannot yet be compared on wrong answers.

### Against Tuệ's earlier corner clicks (20 Dec; exploratory, no rule fixed beforehand; round 4 left out)
Clicks pooled from rounds 1-3, the three corner-fix pages and the two corner review pages (`vma-fresh-run/main/...`): 506 clicks,
420 distinct 2nd-edition corners, 92 sheets with all four (80 corners clicked twice, none over 12 px apart). Right = all four
within 12 px of the click. Network = saved 17 Dec answers plus the sides check; current = version 2 alone.
| Sheets | Edge | n | current right / wrong / declined | network right / wrong / declined |
|---|---|---|---|---|
| all with four clicks | single | 53 | 50 / 0 / 3 | 51 / 0 / 2 |
| all with four clicks | double | 39 | 25 / 0 / 14 | 34 / 1 / 4 |
| random draws only (rounds 1-3) | single | 45 | 45 / 0 / 0 | 44 / 0 / 1 |
| random draws only (rounds 1-3) | double | 12 | 10 / 0 / 2 | 12 / 0 / 0 |
The review and fix pages drew sheets where the current finder had trouble, so the first two rows lean against it.
