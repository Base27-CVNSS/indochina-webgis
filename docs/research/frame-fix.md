# Fixing one bad corner of a four-corner frame, with the scale as evidence (rule, 21 Dec 2026, before the code)

Tuệ, 21 Dec: "the scale is still necessary. also i think there can be rules to normalise/fix the map edge for hanoi or tchepone. vang vieng and kompong thom has more than 4 edge. else its 4 corners so i think we can check the bbox/map frame size and reso in the check as they are evidences too".

## Which sheets
Only frames with four corners. Frames with more than four edges (a step or notch: Vang-Vieng (W) on both lists, Kompong Thom (W)) are left out and stay with a person; the layout label "broken frame" (`edge-styles.md`) marks them.

## The fix
Applied when the corner finder declines a corner, or the four corners fail `shape`. For each corner in turn, put it where the other three say (the fourth corner of the rectangle: e.g. SE = NE + SW − NW). A choice is **possible** when the three kept corners:
- meet at a right angle at the middle one (within 0.3°), and
- give sides whose metres per pixel, taking the sheet as 37.5 or 75 km wide and 50 km tall, are the same across and down (within 1%) and inside a scan group (8.1–8.6 m or 14.0–14.6 m, the groups of `scale-witness.md`).

**The fix is made only if exactly one choice is possible**, and the replaced corner was more than 12 px (about 100 m) from where the other three put it. Otherwise the sheet keeps its corners and its reason. The fixed frame then goes to the judge like any other; the witnesses `shape`, `scale`, `km_box` and the rest still apply, and the record names the corner fixed.

## Tests, marks set now
On the sheets placed in run c (4 accepted corners each).
1. **Hide one:** drop each corner in turn and put it where the other three say. Mark: at least 99% within 100 m (12 px), median within 30 m.
2. **Planted:** move one corner of each sheet 30, 60, 120 or 300 px in a random direction (seed 20261236). The fix must pick that corner and put it back within 100 m on at least 95% at 30 px and 99% at 60 px and more; it may decline, but **may never pick a good corner to move: at most 0.5%** at each size.
3. **Run:** replay the decision steps (run d). Every sheet that changes is listed; each newly placed sheet is looked at by Tuệ on the two-map look page with traps, and counts as placed by the program only if the look agrees.
- Kill: mark 1 or the "never a good corner" line of mark 2 missed.

## Scale as evidence
Tuệ asks that frame size and scan resolution count as evidence in the check. Here they do: the three-corner fix rests on them. The `scale` witness itself stays an objector only in the judge: on a fixed frame it would otherwise vouch for the corners it was used to make.

## Result (21 Dec): KILLED on mark 1
- **Hide one:** 2,068 corners of the 517 placed sheets; **94.0% within 100 m** (line 99%), median 43 m (line 30 m), worst 23 px (about 195 m).
- **Planted:** put back 11% (30 px), 68% (60 px), 88–89% (120, 300 px); **a good corner or a wrong place picked on 0.6–5.8%** (line 0.5%).
- **Why:** a scanned frame is not a true rectangle. Paper shrinks and the scan bends it by up to about 0.4%, so three corners place the fourth only within about 200 m; with the scale tolerance the groups need (1%, about 50 px), the three-corner check cannot tell a 30–60 px error from that warp. This is also why the 4th-corner fill of 17 Dec failed.
- **For the map EDA and the paper:** a frame in pixels departs from a rectangle by up to about 23 px (median 5 px, 43 m), so a 100 m placement needs all four corners measured, not three and a rule.
- Not in the pipeline; the code stays for the record (`vma_place/frame_fix.py`, test `score/frame_fix.py`, output `runs/modules-2026-12-21-c/frame-fix-test.txt`). Hanoi (W) and Tchépone (W) stay with a person.
