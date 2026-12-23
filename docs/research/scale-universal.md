# The scale check made universal: scan groups measured by each run, size and resolution as labels (rule, 21 Dec 2026, before the code)

Tuệ, 21 Dec: "yes, make the scale check universal. the scale and size check should also reveal the odd size right. and reso show bad sheet that need human".

## What changes
- **The series profile** (`profiles/series.json`) gives the cell size in km, as before; nothing else in the check is about this series. (The rule first put the printed scale there too. Not needed: metres per pixel come from the cell in km over the frame in pixels. And the change would have made every step that reads the profile, the corner network included, run again; taken back before any result.)
- **A new run step, `scan_groups`,** after the corners of both lists and before any decision, measures the scan groups from the run's own corners: for every sheet whose four corners make a rectangle (`shape`'s side and skew test), metres per pixel across (cell width over frame width) and down (cell height over frame height). Sheets where the two agree within 2% are one-cell sheets with square pixels; their "down" values, sorted, split into groups wherever two neighbours differ by more than 2%; a group needs at least 3 sheets. Each group: its median, lowest and highest. Written to the run folder (`scan-groups.json`), read by the judge as an input of every sheet.
- **The `scale` witness** uses those groups instead of numbers in the settings: it objects when across and down differ by more than 2%, or their mean lies outside every group's range widened by 1% (first 5% around the medians; changed after run d's first try, where 5% around 8.22 also held 8.01, so the objection on Cao-Bang (W) and (E) was lost). Still never says yes.
- **Each sheet gets a size label** from the same numbers, using its own "down" value as its scale (a side fits a group when it lies in the group's range widened by 1%; first tried as 5% from the median, changed on the first trial because 5% spans two groups and called a taller sheet narrower): *one cell*; *width N km* (two cells when N is within 2% of twice the cell); *height N km*; *fits no scan group* (neither side fits a group: a bad scan or bad corners, for a person); *corners not a rectangle* (for a person, or a frame of more than four edges). The label is in `sheets.tsv` and in the run's `scan-groups.json`; it informs, it does not decide.
- Run order: corners of both lists, then `scan_groups`, then the decision steps of both lists.

## Marks, set now
1. **Groups:** on this series the step finds groups whose medians are within 1% of 8.47 and 14.3 m per pixel (8.2 may be its own group or join 8.47).
2. **No decision changes:** replaying the decision steps on run c's readings (run d) gives the same 566 decisions as run c.
3. **Planted wrong sizes:** with the measured groups, the witness still catches 100% of the five planted kinds on the 546 placed sheets, and objects to none of them.
4. **Labels:** no placed sheet is labelled *fits no scan group*. The odd sizes found are listed and compared with the EDA (Section 3: 36 records off one cell along one side, four of them two cells) and with the six named in `scale-readers.md` (Haut-Donnaï and Luân Châu two cells wide, Cao-Bang (W) and (E) taller, Quang Ngai wider, Thakhek).
- Fail on 1–3: the change is not kept. Mark 4 is reported as found.

## Result (21 Dec): kept, the default
Run d (`modules-2026-12-21-d`, decision steps only on top of run a, 3 min, commit `14ac98a6`):
1. **Groups: met.** The run finds three from its own corners: 8.22 m per pixel (21 sheets), 8.46 (478), 14.28 (6).
2. **Decisions: met.** 517 placed; all 566 decisions and frames as in run c. The witness adds "scale objects" on three sheets already stopped (Vang-Vieng (W) on both lists, one more), and keeps its objection on Cao-Bang (W) and (E).
3. **Planted: met.** 0 of 546 placed objected to; 546 of 546 caught for each planted kind.
4. **Labels:** 505 one cell; 14 taller (52.9–70.4 km), 17 wider (40.8–57.2 km), 3 two cells wide, **34 odd sizes found with nothing told** (the EDA's list had 36, by hand); 27 corners not a rectangle; **0 "fits no scan group"**. 29 of the odd-size sheets are placed, each on its real size.
- **What the labels say of the 49 stopped sheets** (each line with its size in `sheets.tsv`): 27 corners not a rectangle (bad corners, a cut scan or a stepped frame: corner work), 5 odd sizes (Cao-Bang (W), (E) about 53 km tall, Phan-Rang (E), Thakhek, Soukhouma), 17 one cell (the size is right: only the cell is in doubt). Of the 20 left with a person: 14, 3, 3.
- **For another series:** a new profile with its cell size; the groups come from its own scans. The rest is unchanged.
