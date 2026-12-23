# Models

The 11 trained networks of the placement run. The files are local only (`*.pt` is gitignored); `shasum -a 256 -c SHA256.txt` checks a copy.

| File | What it does | Used by | Trained by (retired scripts) |
|---|---|---|---|
| `rough-0..4.pt` | the four corners on a small picture of the whole sheet, each copy trained without a fifth of the sheets | `rough_corners.py` | `corner_finder_folds.py` |
| `corner-0..4.pt` | the exact corner in a 600 px window, double edges, same split | `net_corners.py` | `docs/research/corner-unified.md` |
| `grade-label.pt` | reads a grade label such as 114g70 | `tick_reader.py` | `docs/paper-ticks/draft.md` (v3) |
