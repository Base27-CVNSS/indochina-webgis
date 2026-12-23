# Rough corners for every sheet from a model that never saw it

Written 2026-12-16, before training. Step 2 toward a run from bare scans; follows `corner-finder-fine-step.md` (passed both editions).

- All 566 sheets of the run (218 first-edition, 348 second) are dealt into five folds per edition (seed 20261219). Five models; each sheet's rough corners come from the model that did not train on its fold.
- Labels as in `corner-finder.md`: placed sheets only, the named bad sheets never used for training. Unlabelled sheets are predicted but never trained on.
- Architecture, loss and augmentation unchanged. Training stops at epoch 36 of the 60-epoch schedule, the epoch frozen in the first test; nothing is chosen on the held-out folds.
- No pass mark here: this step makes inputs. The fresh run gets its own rule, committed before it starts.
- Limits: a sheet's twin in the other edition, or its other half, can be in training. The first-edition fine step (U-Net) was trained on 120 sheets of this edition and is not refitted, so first-edition results must be reported separately for the sheets it did not see.

## Result: training done (2026-12-16, Colab T4, session stopped)
Five models trained on Colab (36 epochs each, about 9 min a fold; same code and seeds as the Mac, whose epoch-6 loss matched, 117.6 vs 118.3). Uploaded to the VM: 1,132 overview files, labels, the training script. Weights `work/indochine-100k/corner-finder/folds/fold0-4.pt`; guesses `folds/rough-corners.json` (566 sheets, each from the model that did not train on its fold).

Held-out check on the labelled sheets (information only, not a test with a pass mark; the sheets of the finder's first test are among them):

| Edition | labelled sheets | corners in reach | sheets with all four in reach | largest miss |
|---|---|---|---|---|
| 2nd (60 px) | 310 | 1225 of 1240 (98.8%) | 303 | 167 px |
| 1st (100 px) | 179 | 705 of 716 (98.5%) | 171 | 779 px |

The other 77 sheets (the 87 handed to a person, the odd frames) have guesses but no label to score them against.
