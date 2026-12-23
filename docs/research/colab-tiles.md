# Colab fetches the tiles itself (test, 16 December)

**Question.** Can a Colab machine fetch the print-vote strips straight from our tile host (tiles.maparchive.vn, R2, no Worker) and build the same pixels as the laptop? If yes, Colab OCR needs no 1–2 GB upload: only code and strip boxes go up. Tuệ's yes for a 5-sheet test.

## Rule (written before the run)
- **Sheets:** the first 5 second-edition sheets of the print-vote set `all2`, both strips each (10 strips, ~250 tiles).
- **Colab:** a CPU machine downloads each tile from tiles.maparchive.vn (generic client name), pastes it exactly as `cell_from_print_both.strips` does, and returns per tile the sha256 of the bytes, per strip the sha256 of the decoded pixels, plus timings.
- **Pass:** every tile's bytes equal the laptop's cached tile, and every strip's pixels equal the laptop's strip (`print-cell-561/strips`). Reported: requests, failures, MB, seconds, Pillow and libjpeg versions on both machines.
- If tiles match but pixels differ, Colab decodes JPEG differently: Colab-cut pieces would then be a new reader input (method change), and OCR on Colab would keep using uploaded pieces.

## Result 1 (16 December): FAIL, cause found
- Colab fetched all 432 tiles (0 failed, 5.9 MB, 337 s, median 0.69 s per tile one at a time; 6 min with the VM).
- **Colab's bytes equal the laptop's bytes fetched now** from tiles.maparchive.vn (checked on one tile).
- **But the laptop's tile cache is not the downloaded file:** `vma_core/iiif.py:343` decodes each tile and saves it again as JPEG quality 90. Re-saving a downloaded tile on the laptop reproduces the cached file byte for byte (5 of 5). All 3,000 sampled cache tiles (of 211,621, fetched 9 Nov to 16 Dec) are such re-saves. Pixel difference against the original on one tile: mean 0.62, max 15 grey levels.
- So 0 of 432 tiles and 0 of 10 strips matched. Consequences: (a) every reader in the pipeline reads tiles that went through one extra JPEG pass; (b) the run that first fetches a tile uses the original pixels, later runs the re-saved ones; (c) another machine reproduces the cache only if its encoder gives the same bytes (Colab: Pillow 13.0 / libjpeg API 6.2; laptop: Pillow 12.0 / 8.0).

## Rule 2 (written after result 1, before the second run)
Same 5 sheets; Colab re-saves each tile exactly as `iiif.py:343` does (decode, RGB, JPEG quality 90) and pastes the re-saved tile. **Pass:** the re-saved tile bytes equal the laptop's cache for all 432 tiles and the strip pixels equal for all 10 strips. If they differ, Colab-built strips are a new reader input (method change).

## Result 2 (16 December): FAIL
- Re-saved on Colab, **371 of 432 tiles** equal the laptop's cache byte for byte, 61 differ; **8 of 10 strips** equal.
  The two JPEG encoders (Colab Pillow 13.0, libjpeg API 6.2; laptop Pillow 12.0, 8.0) agree on most tiles, not all.
- Speed: 0 failed, median 0.12 s per tile (tiles now in Cloudflare's cache), 75 s for the whole job with the VM.

## So
- Colab can fetch our tiles itself, quickly, with no upload. But the pipeline's tile cache stores a re-saved copy,
  and re-saving depends on the machine, so a run on another machine does not see exactly the same pixels.
- Fix (a method change, so it needs its own test): store each tile **as downloaded** (`vma_core/iiif.py:343`). Then every
  machine starts from the same bytes, and only JPEG decoding could differ. Test before adopting: (1) Colab-decoded and
  laptop-decoded strips from the original bytes are identical; (2) the print vote gives the same answers from original
  tiles as from the re-saved ones on the 30 + 154 test sheets (the region-crop test already showed the vote is not moved
  by a re-encoding of this size: 30 of 30). Added to `work/placement/OPTIMISE-PLAN.md` as a step before Colab OCR.
- Until then, Colab OCR keeps uploading pieces cut on the laptop.


