# Tick frame check (2nd edition): rule, fixed before the band is measured

Written 17 Dec, after the fresh-run look (`fresh-run.md`), before measuring any of the sheets below.

**Question.** Do the printed coordinate ticks tell a right frame from a wrong one, with limits not taken from the sheets that showed the fault?

**Witness.** `scripts/indochine100k/tick_position_check.py`: each tick whose label the tick reader (v3) accepted, located in pixels; the placement's affine fit says where that tick falls; error per axis in metres (longitude, latitude), median per sheet.

**Band sheets.** 30 sheets drawn at random (seed 20261218) from the 2nd-edition sheets placed by both `corpus-o` and `fresh-c` with the same control points (within 5 m), leaving out the 5 controls already looked at and the 11 moved sheets. Only these 30 set the band.

**Band (fixed now).** Per axis: centre = median of the 30 sheet medians; half-width = max(150 m, 4 x MAD of the 30 sheet medians). A sheet passes when both axis medians fall inside, using at least 2 ticks on that axis; fewer than 2 on an axis = "too few ticks" (counts as not checked, not as pass).

**Use.** The band is written into this file after measuring, then frozen. Its test is a new named fresh run with the check added as a route signal (outside the band, or too few ticks, goes to a person); that run needs Tuệ's yes. The 11 moved sheets and the 5 first controls are reported against the frozen band as information only, not used to set it.

## Band (measured 17 Dec on the 30 band sheets, now frozen)
- Longitude centre **+521 m**, half-width **150 m**; latitude centre **-33 m**, half-width **150 m** (4 x MAD was under 150 m on both axes, so the floor set the width).
- The 30 band sheets themselves: 25 pass, 4 too few ticks on an axis (Dong-Hoi (W), Bac-Ninh (E), Lao-Kay (E), Beng Lovéa (E)), 1 outside: **Són La (W)** (longitude ticks -776, +489, -164, +2,187 m: either mislocated ticks or a wrong placement in both runs; needs a look).
- Cost: 2,495 tile requests from R2 (estimate was about 2,400), 1 catalogue read. Output `work/placement/looks/tick-pos-band.json`, `band-result.txt`.

## Seen sheets against the frozen band (information only)
- Fresh run, 11 moved sheets: 9 outside, 2 too few ticks (Tang Phloch (E), Mahaxay (W)). None passes.
- Reference, same 11: 9 pass, 2 too few ticks. None outside.
- The 5 first controls: 4 pass in both runs, 1 too few ticks (Muong-Song-Khone (E)).
So on the sheets seen so far the check never passes a wrong frame, and it sends about 1 sheet in 7 to a person for too few ticks. The real test is the new named fresh run (needs Tuệ's yes).

## Finder fix (written 17 Dec before testing it; Tuệ away, heavy runs allowed)
Són La (W), the one band sheet outside, is a finder fault, not a placement fault (looked at: `work/placement/looks/son-la-w-*.png`): two longitude ticks snapped to the frame line at the corner, one to a graduated-bar mark 200 px from its label. Two general rules, chosen before any test, applied to every sheet:
- **R1 corner zone:** a snapped tick within 1% of the side's length from either end of that side is dropped (that is the frame line crossing, never an interior tick: interior ticks are already kept at least 1% from the frame by the harvest).
- **R2 ratio test:** in the search window, if the second-strongest stroke (more than 10 px from the strongest) scores at least 0.8 of the strongest, the tick is ambiguous and dropped.
The band stays as frozen (+521 / -33 m, 150 m). The fixed finder is re-run on the same 30 band sheets and the seen sheets; the counts are reported both ways. If the fix sends more band sheets to "too few ticks" than it rescues from "outside", it is not used.

### Finder fix result: not used (17 Dec)
On the 30 band sheets: old finder 25 pass / 4 too few / 1 outside; fixed finder 23 pass / 7 too few / 0 outside. It moved Són La (W) from outside to too few and sent two passing sheets (Mon-Cay (W), Muong Phalane (W)) to too few, so by the rule above it is not used. Per tick, the old finder mislocates 17 of 390 ticks on the band sheets (4.4%; judged against the reference placement); the ratio test separates them only partly (median ratio 0.29 good, 0.86 bad). The weak point is the per-sheet median when a sheet has 2-4 ticks on an axis, not the finder itself. Next: fit the frame from all ticks with outlier rejection (`tick-frame-fit.md`).
