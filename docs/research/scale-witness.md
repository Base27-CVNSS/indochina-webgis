# The map's scale as a witness (rule, 21 Dec 2026, before the code)

Tuệ, 21 Dec: the scale "is needed when i said do map eda, so add to the pipeline and paper". It should have been in the source look of 20 Dec (`edge-styles.md`), not found after a failed test.

## What the maps say (EDA, all 517 sheets placed in run b)
Every sheet is printed at 1:100,000, so a frame's size in pixels, against the ground it claims, gives metres per scan pixel.
- **Three groups, the same for single and double edges:** 490 sheets at 8.47 m per pixel (within 1%), 21 at about 8.2 (scanned 2–4% finer), 6 at about 14.3 (scanned at 0.59 of the usual size). Single: median 8.47, double: 8.48.
- **Pixels are square:** metres per pixel across and down agree within 1% on every placed sheet.
- **The scan's size alone is a poor guide:** the scan is 1.07–1.29 frame widths wide, so it predicts the scale only within about 10%.
- So size in pixels does not give size on the ground (Section 3 already says this), but the scale does sit in two tight groups: a frame whose claimed ground and pixel size give neither is wrong.

## The witness
`scale`: for a claimed frame and the corners found, metres per pixel across (claimed width over the mean of top and bottom in pixels) and down (likewise).
- **Objects** if the two differ by more than 2%, or if their mean is not within 5% of 8.47 or of 14.3.
- **Otherwise silent.** It can stop a sheet; it can never place one, because a frame of the right size is no proof that its corners are right.
- It reads the corners, so it is one more frame witness, like `shape`. `shape` checks height over width; `scale` checks size, which `shape` cannot see when both sides are wrong by the same factor (two cells for one, a coarse scan taken for a usual one).
- Settings in `profiles/types.json` (judge): `scale_m_px` [8.47, 14.3], `scale_tol` 0.05, `scale_xy` 0.02. On both lists.

## Test, marks set now
1. **No false alarms:** on the 517 placed in run b and the 29 placed with help, it objects to none. Any objection is looked at before anything else.
2. **Planted frames:** for each placed sheet, the claimed frame made twice as wide, half as wide, twice as tall, half as tall, and both sides twice (same shape, wrong size). It must object to at least 99% of each; the last kind is the one `shape` misses, so it is reported alone.
3. **Replay:** run b's decision steps with the witness on. Every changed decision is listed and looked at. Expected: none, since the run already places only frames that pass `shape`, `km_box` and the rest.
- **Pass** = 1 with no objection, 2 at 99% or more on each kind. Then it becomes the default on both lists.
- The tolerances were chosen from the same 517 sheets they are tested on (8.18–8.51 sits inside 8.47 ± 5%), so test 1 is not blind; test 2 is.

## Result (21 Dec)
1. **No false alarms: met.** It objects to none of the 546 placed sheets (517 in run b, 29 with help).
2. **Planted frames: met.** Caught 546 of 546 of each kind: twice or half as wide, twice or half as tall, and both sides twice (the kind `shape` cannot see).
3. **Replay (run `modules-2026-12-21-c`, decision steps only on top of run a, 4 min):** 517 placed, as in run b; no sheet placed or moved differently. It adds an objection on three sheets that were already stopped: Ron (W) (1st list), and **Cao-Bang (W) and Cao-Bang (E), the two sheets Tuệ's look called "different"** (`left-25-help.md`): the scale says the same as the eye, independently.

**Pass: the default on both lists since commit `21529965`.** Weak as evidence of safety in the run itself (it changed no decision); its use is as a guard on frames that later steps or other series propose.
