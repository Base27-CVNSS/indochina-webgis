# Region crops from the image server instead of tiles (test, 16 December)

**Question.** Can the pipeline fetch each margin strip as one or two IIIF level-1 region requests (iiif.maparchive.vn, stitched by the Worker) instead of ~25 full-resolution tiles from R2, without changing what it reads?

**Why.** Tile fetching is the pipeline's main cost in requests (7,490 for 149 sheets on 16 December). Tuệ's ask; Tuệ's yes for bulk region requests to the image server for this test.

## Rule (written before any request)
- **Sheets:** the 30 second-edition test sheets of `cell-from-print` (their tile-built strips gave 30 of 30 true cells).
- **Fetch:** each strip box exactly as the pipeline cuts it, as `region/max/0/default.jpg`; a strip longer than the server's 4,000 px or 2 Mpx limit is split into equal parts. Also one whole-scan image per sheet at `!1024,1024` (for scout and rough-corner use; measured, not scored).
- **Read:** the frozen method unchanged (tick reader, PP-OCRv5, vote).
- **Pass:** the print-vote answer is the same as from tiles on 30 of 30 sheets. Reported: requests, bytes, time per request, pixel difference against the tile-built strips, and the label readings that differ.
- **Budget:** about 160 requests (≤ 2 per strip, 1 small image per sheet, info.json where not cached).
- If it passes, the pipeline's fetch step may switch to region crops; if one answer changes, it stays on tiles.

## Result (16 December): PASS
- **Answers:** the print vote gave the same cell on **30 of 30** sheets. The labels read were identical on 24; on 6 (Tam Ky (W), Than-Poun (W), Vinh (W), Kas Moul, Phnom Deck (W), Phu Gia) the set of accepted label values differed slightly but the cell did not. Pixels: mean absolute difference 3.1 grey levels (max 4.8) against the tile-built strips (JPEG re-encoding).
- **Requests:** 120 region requests (2 per strip, as strips are ~4,530 px long, over the 4,000 px side limit), none failed, against **2,528 tile requests** for the same strips: 21 times fewer. Bytes: 14.4 MB against 46.9 MB.
- **Time:** median 2.2 s per region request (max 6.2 s), done by the image Worker; the small whole-scan images (`full/1024,/0/default.jpg`; `!w,h` gives 501) took median 4.2 s, 0.36 MB each.
- **Usage on the server:** 150 Worker requests in all for 30 sheets (1 % of a free day, nothing on the $5 plan). Worker CPU time per request is not visible from here; the Cloudflare dashboard has it.
- **Next:** the pipeline's fetch step may switch to region crops; the 6 label-level differences mean the switch is a new reader input, so the next reference run with region crops is scored against this one (same cells), not assumed equal.

