# Print vote with text read on a Colab GPU instead of this Mac's CPU (test, 16 December)

**Question.** Does the print vote give the same answers when PP-OCRv5 (`margin-v1`) reads the margin pieces on a Colab T4 instead of the laptop CPU? Tuệ asked to run OCR on Colab to save time (the CPU took ~1 h per edition).

**Why a test.** GPU texts are not byte-identical to CPU texts (`vma_place/ocr.py`); the print vote was frozen and tested on CPU texts. The 12 Dec check (same reads on typed crops) did not cover margin pieces.

## Rule (written before the run)
- **Sets:** 1st edition `test1` (154 sheets) and 2nd edition `rest` (297 sheets), from `cell-from-print-both`; same strips, same tick-reader reads; only the OCR device changes.
- **Pass:** the vote's answer (a cell or no answer) is the same as on CPU for every sheet of both sets. Reported: sheets that differ, pieces read, wall time on Colab, upload size.
- If it passes, pipeline runs may read margins on Colab (`VMA_OCR_DEVICE=colab`, wired after the current corpus run). If one answer differs, OCR stays on CPU.
- Only the margin crops go to Colab (VMA's own public scans); text comes back; the VM is stopped after the job.

## Result (run 16 Dec, written up the same night): FAILED

Answers differ on 9 of 154 first-edition and 2 of 297 second-edition sheets (`work/indochine-100k/ocr-gpu-test/result.json`).
No difference is a wrong cell: every one is answer against no answer, and every answer given is the placed cell.

| Set | CPU answered, GPU not | GPU answered, CPU not | Wrong cell either way | Colab time |
|---|---|---|---|---|
| 1st edition, test1 | 7 | 2 | 0 | 31.5 min |
| 2nd edition, rest | 0 | 2 | 0 | 24.4 min |

Verdict as written: fail; OCR stays on the CPU and `VMA_OCR_DEVICE=colab` is not wired. GPU texts are close to CPU texts but
not the same, and near the vote's thresholds that flips answers. Since the CPU texts are now cached per piece, a rerun spends
seconds on OCR, so Colab would only help a large batch of new pieces; such a batch would need its own frozen GPU test.
