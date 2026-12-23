# The automatic error measure (paper Sections 4.2, 5.2, 5.3)

Rule: `docs/research/auto-measure.md` (sha256 in `auto-measure-rule.sha256`), written 22 Dec 2026 before any reading on the present positions, scored once.

| File | What |
|---|---|
| `automeasure.py` | the measure: `read` (rivers and relief, 12 km squares), `plant` (shifts of 300/600/1,000 m on 40 sheets), `score` → `score.json` |
| `score.json` | per sheet: measured, error, offset, interval; planted results; summary (575 sheets: the 566 + the 9 placed by the trial) |
| `measure5.json`, `readings-5/`, `measure3.py`, `measure4.py` | the 5 records placed last (degree lines, looks), measured with the same rule; scripts are a record only |
| `annotations/` | positions of the 14 records added last (9 trial, 5 placed last); the 566 are in `work/placement/publish-tied/new/` |
| `stats.py` → `stats.json` | per sheet: automatic error, area (Cambodia + southern Laos), edge; prints the tables of Section 5 |
| `neigh.py` | do neighbouring sheets share their offset (by band of error) |
| `sheets-all-581-trial.tsv`, `ids14.txt` | the trial's decisions on all 580 and the ids of the 14 added |
| `check9.py` | record only: how the 9 trial sheets were read |

Not kept (gitignored): `read/`, `plant/` (working folders), `pictures/` (scan pictures of the 9; third-party, rebuilt from the tile host).
Run everything again: `scripts/placement/final_rerun.sh` (plan: `docs/research/final-rerun-plan-2026-12-23.md`).
