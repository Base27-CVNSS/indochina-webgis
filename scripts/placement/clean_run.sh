#!/bin/bash
# The clean run on the modules: all 566 sheets, every module once, into one new folder. Plan: docs/research/clean-run-plan-modules.md
#   VMA_MAIN=... scripts/placement/clean_run.sh NAME [workers]      the same name again resumes it, on the same code only
# Nothing is downloaded. It stops at the first module with an error or a sheet left waiting. Do not edit the code or the inputs while it runs.
set -euo pipefail
cd "$(dirname "$0")/../.."; RUN=$PWD/work/placement/runs/$1; J=${2:-3}; : "${VMA_MAIN:?}"
unset VMA_START VMA_DOWNLOAD VMA_IN_ENV
git diff --quiet HEAD -- scripts work/placement work/core work/indochine-100k/grid-cells-561.json || { echo "code or inputs differ from the commit"; exit 1; }
NEW=$(git status --porcelain -- scripts work/core work/placement/vma_place work/placement/inputs work/placement/score); [ -z "$NEW" ] || { echo "files not in the commit:"; echo "$NEW"; exit 1; }
(cd work/placement/models && shasum -a 256 -c SHA256.txt > /dev/null) || { echo "a network differs from its recorded hash"; exit 1; }
TREE="$(git rev-parse HEAD:scripts) $(git rev-parse HEAD:work/placement) $(git rev-parse HEAD:work/core)"
if [ -e "$RUN" ]; then [ "$(cat "$RUN/code.txt")" = "$TREE" ] || { echo "this run was started on other code"; exit 1; }
else mkdir -p "$RUN/results"; echo "$TREE" > "$RUN/code.txt"; git rev-parse HEAD > "$RUN/commit.txt"; fi
export PYTHONPATH=work/placement VMA_RESULTS=$RUN/results VMA_TYPES=$RUN/types.json
say() { echo "$(date '+%H:%M:%S') $*"; }
say "start, commit $(cat "$RUN/commit.txt"), $J workers"
[ -e "$RUN/rough-corners.json" ] || "$VMA_MAIN/work/ocr/.venv-train/bin/python" -m vma_place.rough_corners "$RUN/rough-corners.json" work/indochine-100k/corner-finder/folds/rough-corners.json
[ -e "$VMA_TYPES" ] || python3 - "$RUN" <<'P'
import json, sys
from pathlib import Path
R = Path(sys.argv[1]); t = json.loads(Path("work/placement/vma_place/profiles/types.json").read_text())      # the committed settings; only the rough corners are this run's own
t["all"]["cut"]["rough"] = t["all"]["net_corners"]["folds"] = str(R / "rough-corners.json"); t["all"]["judge"]["scan_groups"] = t["all"]["verdict"]["scan_groups"] = str(R / "scan-groups.json"); (R / "types.json").write_text(json.dumps(t, indent=1))
P
go() { e=$1; shift; for m in "$@"; do say "$m $e"; python3 -m vma_place.cli run "$m" --edition "$e" --jobs "$J"; done; }
go 1st cut type net_corners corners
go 2nd cut type net_corners corners
say "scan groups"; python3 -m vma_place.scan_groups "$RUN/scan-groups.json"
go 1st box_numbers verdict
go 2nd strips ticks grades strip_text margin diagram corner_km km_box box_numbers scale place tick_labels check neighbours judge edges verdict
say "second look"; "$VMA_MAIN/work/ocr/.venv-train/bin/python" -W ignore -m vma_place.second_look "$RUN"
say "line check"; python3 -W ignore -m vma_place.line_check "$RUN" 4
python3 -m vma_place.cli status
python3 work/placement/score/table.py "$RUN" --write; say "finished"
