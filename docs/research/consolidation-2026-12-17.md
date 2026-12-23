# Consolidation before the clean run (17 Dec 2026)

Tuệ, 17 Dec: "ok do the consolidation and cleanup now, then we will do a fresh run".
Plan it follows: `work/placement/CONSOLIDATE.md` (16 Dec). Rule written before any edit.

## Question

Can the code be made one set (one profile per edition, one place for the shared decision parts, a script index, no
orphans) **without changing a single placement**?

## What the run calls today (counted 17 Dec, before any edit)

- `vma-place run --corpus indochine-100k` reaches about 80 of the 334 scripts in `scripts/indochine100k` and `scripts/placement`
  (profiles, plus the modules they import).
- The 2nd edition's tick check (S20) lives only in a variant profile (`indochine-100k-2nd.tickframe.json`).
  Runs `fresh-d` and `fresh-e` used it; the default profile does not have it.
- Both routes repeat the same pieces: the hard-signal list, the "print names the catalogue cell" test, the cell-compare helper.
- Of the other scripts, 175 are named in a doc (they are the research record and Table S1 cites them) and 101 import a script the run calls.

## What changes, and what does not

| # | Change | Touches stage scripts? |
|---|---|---|
| K1 | The default 2nd-edition profile gets the tick check (`tick_frame: check`). The variant file goes. The `frame` mode of S20 (frame from ticks, FAILED 17 Dec) is removed from `route_561`. | no |
| K2 | One module `decide.py` holds the hard-signal list, the cell compare and the print-vote verdict; `route_561` and `route_325` call it. | no |
| K3 | `vma-place check` also tests that every local module a stage script imports exists. | no |
| K4 | `PIPELINE.md`: every script the run calls, by stage, written by `pipeline_index.py` from the profiles (so it cannot drift). | no |
| K5 | Orphans (reached by no profile, named by no file in the repo) are moved with `git mv` to `scripts/_retired/` with a list. **Nothing is deleted.** Scripts named in a doc stay where they are, because the docs cite their paths. | no |

Not in this step, on purpose: one route function for both editions. The 1st edition computes its own frame from the
print, the twin and typed values; the 2nd takes its frame from the corner step. Merging them rewrites a tested decision
and cannot be proved equal by this test alone. It stays open (ledger) and goes after the paper.

## Rule (fixed now)

**Equivalence test.** Edits K1–K3 touch decision code only, so every stage is a cache hit and nothing is fetched.
Run `vma-place run --corpus indochine-100k` with the new code into a new run directory, on the inputs `fresh-e` used.
Compare with `fresh-e`:

- `indochine-100k-2nd/routing.json` and `indochine-100k-1st/routing.json`: `placed` (names, sheet ids, gcps, how) and
  `to_person` (names, stage, signals) must be **identical**;
- `corpus-sheets.json`: identical.

**Pass:** all three identical, and `vma-place check --corpus indochine-100k` ready.
**Fail:** any difference. Then the change that caused it is reverted (`git checkout` of that file) and reported; no bar moves.
One change at a time: K1, then K2, then K3, each tested before the next.

K4 and K5 are tested by the same run (no difference) plus: `PIPELINE.md` regenerates to the same bytes, and `git grep` finds
no reference to a moved script.

A move that breaks any of these is undone. No result is kept that changes a placement.

## Amendment 1 (17 Dec, before any edit of stage scripts; K1 edit already made, not yet tested): the fresh copy is not committed code

Found while preparing the equivalence test. `fresh-run.md` says "code is the committed code". It is not. `diff` of the fresh copy
(`vma-fresh-run/repo`) against this worktree shows three **stage scripts changed only in the copy** and one profile flag, listed in
`vma-fresh-run/FRESH-CHANGES.md` 1, 5, 6, 11:

| Copy only | What it does |
|---|---|
| `grid_trial_561.py` | the four hand lists (`MOVED`, `CORNER_ERROR`, `PRINTED_X`, `SCAN_SIZE`) set to `{}` |
| `corners_all_561.py` | the nine-start vote (version 2 of step A); the 0.01 px check of the 20 round-2 sheets not applied |
| `corner_model_test_325.py` | recentre the four cuts and ask again when they spread over 3 px |
| profile `indochine-100k-1st.json` | `print_only_cell: true` (candidate) |

Also by hand in the copy: the starting inputs (`build_fresh_inputs.py`, outside the repo), the typed-value answers set to `[]`, and
links for `work/ocr` and the venv. A clean run that must be reported cannot rest on a hand-patched copy.

**New steps (same test rule, same bars; no number is read before they are written):**

| # | Change | Rule |
|---|---|---|
| K6 | The three scripts get a **start mode** passed as a stage argument (so it is in the cache key): `saved` (today's behaviour, the default) or `bare` (hand lists empty; nine-start vote; recentred cuts; no 0.01 px check). The profile key `start` ("saved" or "bare") sets it; `vma-place run --start bare` selects it. | In mode `saved` the three stages produce **byte-identical outputs** to their cached outputs in the main checkout (reference `corpus-o`): `vma-place verify --all` passes. In mode `bare` the stage scripts equal the copy's patched code line for line in effect: same outputs as `fresh-e` on the cached windows. |
| K7 | `build_fresh_inputs.py` and the typed-value emptying move into the repo as one committed script `scripts/placement/make_bare_start.py` that writes the bare starting inputs into a deposit-layout copy and records what it replaced (and refuses to run twice). | Dry run lists the same replacements as `FRESH-CHANGES.md` 1–6 and writes nothing. |
| K8 | `vma-place check` also (a) imports every local module of every stage script (the missing `work/ocr` path of fresh-a would have failed here) and (b) refuses a copy whose stage scripts differ from the commit it names unless the difference is the declared start mode. | The preflight run on the current fresh copy must **fail** on (b) (the copy is hand-patched); on a clean copy it passes. |

Failure rule: any difference in `saved` mode reverts that script. Nothing is deleted.

## Log

| Step | State |
|---|---|
| K1 | **PASS** 17 Dec. Default 2nd-edition profile carries the tick check; variant file removed; `frame` mode removed from `route_561` (0.8). Run `2026-12-17-equiv-k1` (fresh copy, all stages cache hits, nothing fetched): both `routing.json` and `corpus-sheets.json` identical to `fresh-e`. Side effect, stated: `vma-place verify --all` against `corpus-o` (the paper's 479, run without S20) no longer reproduces the 2nd edition by design; the clean run replaces that reference. |
| K2 | **not done, on purpose.** The shared decision parts (hard-signal list, cell compare) are three lines each in two routes. Moving them adds a module and a risk for no change in what runs. One route function for both editions stays open (reason above). |
| K3 | **PASS.** `vma-place check` imports every start-up import of every stage script and fails when it is found in no local folder and not installed (lazy imports inside functions are not counted). Tested: `twin_fetch_561.py` needs `iiif_tiles`; found in the checkout, not found in a copy without `work/ocr` (the fresh-a failure). A stage can declare a resumable file it creates (`creates`), which the check then accepts as absent. |
| K4 | **PASS.** `vma-place index --corpus indochine-100k` writes `work/placement/PIPELINE.md` (every stage, script, argument, python, output; 25 imported modules; the four steps outside the runner) and `pipeline-files.json` (sha256 of 86 files). `index --check` regenerates both and compares: current. |
| K5 | **PASS.** 50 scripts moved with `git mv` to `scripts/_retired/` (list and last commits in `RETIRED.md`). Rule: no profile reaches it and no file in the repository or in the private notes names it. `git grep -w` for each of the 50 names outside `_retired/`: no hit. 5 more orphans were kept because they make the bare start or publish (`corner_finder_folds`, `corner_finder_fine_step`, `harvest_ticks`, `publish_325`, `publish_561_run`); `names_325` was kept because a private note names it. Nothing deleted. |
| K6 | **PASS after one failed test.** Start mode `saved`/`bare` (profile key `start`, `vma-place run --start bare`, env `VMA_START`; part of the cache key of the stages that read it). *Saved mode:* the four stages (grid-trial, corners-refine, trial-refined, 1st-edition corners-model) re-run with the new code into the main checkout: all outputs **byte-identical** to the cached files (6 files compared). *Bare mode, first test (`equiv-k6`): FAIL.* One sheet differed from `fresh-e`: Anlong Veng (E) placed here, to a person there. Cause: `margin_cell3_561.py` and `flag_561.py` read the hand lists by parsing the text of `grid_trial_561.py`, so the switch there did not reach them; the hand-patched copy hid this because its file text was empty. Fix: both honour `VMA_START=bare`. *Bare mode, second test (`equiv-k6b`): PASS.* `routing.json` of both editions and `corpus-sheets.json` identical to `fresh-e`; every stage output byte-identical; margin-cell3 and flag re-ran, all else hit. The bar was not changed. Saved mode for the two extra scripts: K6b. |
| K6b | **PASS.** Saved mode of `margin_cell3_561.py` and `flag_561.py`: both re-run in the main checkout with the new code; `margin-cell3-561.json` and `flag7-561.json` byte-identical to the cached files. |
| K7 | **PASS.** `scripts/placement/make_bare_start.py` (was `build_fresh_inputs.py`, outside the repo). Dry run on the fresh copy lists 348 sheet files, 2,784 window files, the 1st-edition audit file, 1,744 crop files and 2 typed-value files: the same replacements as `FRESH-CHANGES.md` 1, 2, 4. It writes `bare-start.json` (sha256 before and after for each file), refuses to run twice and refuses to run in a git checkout. Not run for real (the copy is already built). |
| K8 | **PASS.** `vma-place check` compares the files the run executes with `pipeline-files.json`. Against the hand-patched copy as it was: 12 of 86 files differ (`corner_model_test_325.py`, `corners_all_561.py`, `grid_trial_561.py`, the 1st-edition profile flag and the vma_place code not yet synced), so the check fails, as the rule required. After syncing the committed code, the only difference left is the 1st-edition profile flag `print_only_cell`, which is the candidate rule awaiting Tuệ (D1 in `clean-run-protocol.md`). |
| K9 (added) | **done.** Every run manifest now holds an `environment` block (start mode, code commit or the hash of the code index when there is no git, `pip freeze` of each of the four Python environments saved in `environments/`). `vma-place clean` lists what a run derives (stage cache entries, stage outputs, resumable files); removes only with `--yes`, only in a deposit-layout copy, and only when the cache lies inside it. Lists 69 files in the fresh copy. **`--yes` was not run anywhere** (auto mode blocked a test that would have used it; the list-only mode and the guards were tested instead). Protocol: `clean-run-protocol.md`. |

**Found on the way (not fixed, for the clean run).** (1) The tick strips the `ticks` stage reads (`tick-harvest-all`) are made by `harvest_all_ticks.py`, which is not a stage; a clean run must run it first, at the bare corners. (2) `tick_frame_fit.py` keeps its own list of 11 moved sheets (`MOVED`); it is used only to sort the report counts, not the S20 verdict. (3) Trained files the run reads (`tick-nn3/weights.pt`, the corner U-Net, the five fold models) are inputs with hashes in the manifest; their training used operator labels, which is allowed as training data. (4) `grid_trial_561.py` reads `correction-561-d-table.csv`, the sheet table made from earlier corrections; it has not been checked for operator values beyond the sheet list.
