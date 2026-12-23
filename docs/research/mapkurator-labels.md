# mapKurator's text spotter on our margin labels

**Question.** Do the Machines Reading Maps models (mapKurator spotter-v2, knowledge-computing/mapkurator-spotter) read the grade labels in our sheet margins better than the two readers we use?

**Why.** Reading coordinates is prior art. Before building more on our own reader, try the published one (placement-asks row 6).

## Rule (written 16 December, before any run)

- **Sheets and crops:** the same strip pieces and the same truth as the reader comparison of 16 December: 2nd edition, the 30 test sheets of `cell-from-print`; 1st edition, the 20 development sheets of `cell-from-print-both`. Nothing is tuned on them.
- **Models:** their two public weights, as released: the coordinate model (characters 0-9 ' " °) and the English model (96 characters). Settings from their `inference_*_test.yaml` (threshold 0.3, test size 1600-1892). No retraining.
- **Score:** the same scorer as our readers. A label counts as read right when a reading of that value lies within 0.015 grade of where the label belongs. "Values that do not fit" = values read only in the wrong place.
  - The coordinate model cannot write "G". For it a reading also counts as a label when it is 3+2 digits (longitude, 100-119) or 2+2 digits (latitude, 10-29), with or without ° ' " between. This is written now, before seeing any output.
- **Pass mark:** keep a model as an extra reader only if, in **both** editions, it reads right more labels than our best reader on at least one axis, without more values that do not fit than the general reader (PP-OCR) gave. Our figures: 2nd edition longitude 92% (tick reader), latitude 84% (tick reader); 1st edition longitude 88% (PP-OCR), latitude 62% (PP-OCR). Also reported, not used for the verdict: the gain from adding it to our two readers.
- **Licence:** code and weights CC BY-NC 2.0. This is a research test; nothing ships on the site before Tuệ decides.

## Result (16 December, scored once): FAIL, not used

Run on a Colab T4: their code as released, built against today's PyTorch with three compile fixes (no change to the model); both weights from their Drive links; 1,220 pieces, ~5 min per model. Our two readers' figures reproduce the 16 December comparison exactly.

| Labels read right (values read only in the wrong place) | 2nd ed. longitude | 2nd ed. latitude | 1st ed. longitude | 1st ed. latitude |
|---|---|---|---|---|
| Our tick reader | **92%** (1) | **84%** (0) | 80% (2) | 55% (3) |
| General reader, PP-OCR | 73% (2) | 73% (3) | **88%** (4) | **62%** (7) |
| mapKurator coordinate model | 71% (20) | 39% (12) | 48% (29) | 30% (8) |
| mapKurator English model | 37% (12) | 39% (11) | 28% (12) | 19% (13) |
| Our two together | 97% (2) | 85% (3) | 92% (6) | 72% (10) |
| Our two + mapKurator coordinate | 97% (22) | 85% (15) | 92% (33) | 72% (16) |

- **Pass mark not met:** neither model beats our best reader on any axis of either edition, and both give far more values in the wrong place (the coordinate model 8-29 per set against 2-7 for PP-OCR).
- **Added to our two readers, it finds no label they miss** (same counts on all four), and adds 13-27 wrong-place values per set.
- Likely why: trained on synthetic text and US-style degree labels; our labels are in grades with a "G", the 1st edition's are small and often turned; the coordinate model cannot write "G" (it reads "117°40'" for 117G40, which the rule counted).
- **So what:** the published reader was tried first and does worse on these sheets. Our readers stay. One sentence and one row of the test register in the paper.

Outputs (local, not in the repo): their raw JSON `work/indochine-100k/mapkurator-out/`; scores `work/indochine-100k/mapkurator-labels.json`; scorer `scripts/indochine100k/mapkurator_labels.py`.
