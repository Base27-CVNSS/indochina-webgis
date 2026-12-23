#!/bin/bash
# The last rerun for the paper: the committed code on all 580 records from the saved scans, then every number of the paper again.
#   VMA_MAIN=~/Work/Projects/vma-fresh-run/main scripts/placement/final_rerun.sh --check      preflight only (seconds; nothing runs)
#   VMA_MAIN=~/Work/Projects/vma-fresh-run/main caffeinate -i scripts/placement/final_rerun.sh [NAME] [workers]
# Defaults: NAME modules-2026-12-23-a, 4 workers. About 90 min for the run, 30-40 min for the measure. Nothing is downloaded
# (tiles from .tile_cache/ocr). The same NAME again resumes. Do not edit code or inputs while it runs. Plan and marks:
# docs/research/final-rerun-plan-2026-12-23.md
set -euo pipefail
cd "$(dirname "$0")/../.."; ROOT=$PWD; : "${VMA_MAIN:?set VMA_MAIN}"
CHECK=0; [ "${1:-}" = "--check" ] && { CHECK=1; shift; }
NAME=${1:-modules-2026-12-23-a}; J=${2:-4}; RUN=$ROOT/work/placement/runs/$NAME; AM=work/placement/score/auto-measure
TRIAL=work/placement/runs/all-581-trial; PY=work/placement:work/placement/score:scripts/placement:scripts/indochine100k:scripts/_retired/indochine100k
say() { echo "$(date '+%H:%M:%S') $*"; }; fail() { echo "STOP: $*"; exit 1; }

say "preflight"
[ -x "$VMA_MAIN/work/ocr/.venv-train/bin/python" ] || fail "no training venv in VMA_MAIN"
git diff --quiet HEAD -- scripts work/placement work/core work/indochine-100k/grid-cells-561.json || fail "code or inputs differ from the commit (commit first)"
[ -z "$(git status --porcelain -- scripts work/core work/placement/vma_place work/placement/inputs work/placement/score)" ] || fail "files not in the commit"
(cd work/placement/models && shasum -a 256 -c SHA256.txt > /dev/null) || fail "a network differs from its recorded hash"
[ -d .tile_cache/ocr ] || fail "no tile cache at .tile_cache/ocr"
for f in score.json measure5.json stats.json sheets-all-581-trial.tsv ids14.txt; do [ -e $AM/$f ] || fail "missing $AM/$f"; done
[ "$(ls $AM/annotations/*.ann.json | wc -l | tr -d ' ')" = 14 ] || fail "need the 14 annotations of the records added last"
[ -e $TRIAL/sheets.tsv ] || fail "missing the trial run $TRIAL (the baseline to compare with)"
python3 - <<'P' || fail "a sheet has no small picture for the rough corners"
import json
from pathlib import Path
img = Path("work/indochine-100k/corner-finder/img"); ids = set()
for f in ("work/placement/inputs/sheets-1st.json",):
    ids |= {r["sheet"] for r in json.loads(Path(f).read_text())["rows"]}
ids |= {l.split("\t")[0] for l in Path("work/placement/score/auto-measure/sheets-all-581-trial.tsv").read_text().splitlines()[1:]}
miss = [i for i in ids if not ((img / f"{i}.jpg").exists() and (img / f"{i}.info.json").exists())]
print(f"  {len(ids)} sheets, {len(miss)} without a picture"); raise SystemExit(1 if miss else 0)
P
say "preflight passed"; [ $CHECK = 1 ] && exit 0

# NOTE: chain.py, results_numbers.py and paper_numbers.sh name their run; a new NAME must be set there first
# 1. every step on all 580 records, from an empty folder
scripts/placement/clean_run.sh "$NAME" "$J"
# 2. the same answers as the trial (566 = run of 22 Dec, plus the 14 added)?
say "compare with the trial"; python3 work/placement/score/same_as.py "$RUN" "$TRIAL" | tee "$RUN/same-as-trial.txt" || say "DIFFERENCES: see $RUN/same-as-trial.txt; the numbers below are still made, but the paper's counts must be checked"
# 3. the final chain: positions on the printed origin, one reading, the shift and the errors
C=work/placement/score/final-measure/chain.py; say "final measure"; for s in positions read plant score; do PYTHONPATH=work/placement:$AM:scripts/indochine100k:scripts/_retired/indochine100k python3 -W ignore $C $s; done
# 4. every number and figure of the paper; stops if the measured shift is not the one in series.json
scripts/placement/paper_numbers.sh | tee "$RUN/paper-numbers.txt"
say "finished: $RUN/same-as-trial.txt, $RUN/paper-numbers.txt; record the result in docs/research/final-rerun-result-2026-12-23.md"
