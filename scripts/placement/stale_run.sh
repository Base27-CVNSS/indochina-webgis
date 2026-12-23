#!/bin/bash
# A run on top of a finished one: every module of clean_run.sh, but a result of FROM that is still valid for today's code,
# settings and inputs is taken as it is (the store checks each one); only the out-of-date ones run, into NAME.
#   VMA_MAIN=... scripts/placement/stale_run.sh NAME FROM [workers]      FROM: a run folder name, e.g. modules-2026-12-21-a
set -euo pipefail
cd "$(dirname "$0")/../.."; RUN=$PWD/work/placement/runs/$1; FROM=$PWD/work/placement/runs/$2; J=${3:-3}; : "${VMA_MAIN:?}"
unset VMA_START VMA_DOWNLOAD VMA_IN_ENV
[ ! -e "$RUN" ] || { echo "$RUN exists"; exit 1; }; [ -d "$FROM/results" ] || { echo "no run $FROM"; exit 1; }
git diff --quiet HEAD -- scripts work/placement work/core || { echo "code or inputs differ from the commit"; exit 1; }
NEW=$(git status --porcelain -- scripts work/core work/placement/vma_place work/placement/inputs work/placement/score); [ -z "$NEW" ] || { echo "files not in the commit:"; echo "$NEW"; exit 1; }
(cd work/placement/models && shasum -a 256 -c SHA256.txt > /dev/null) || { echo "a network differs from its recorded hash"; exit 1; }
mkdir -p "$RUN/results"; echo "$(git rev-parse HEAD:scripts) $(git rev-parse HEAD:work/placement) $(git rev-parse HEAD:work/core)" > "$RUN/code.txt"
git rev-parse HEAD > "$RUN/commit.txt"; echo "$FROM/results" > "$RUN/under.txt"
export PYTHONPATH=work/placement VMA_RESULTS=$RUN/results VMA_RESULTS_UNDER=$FROM/results VMA_TYPES=$RUN/types.json VMA_UNDER_CHECKED=1
python3 - "$FROM" "$RUN" <<'P'
import json, sys
from pathlib import Path
F, R = map(Path, sys.argv[1:]); t = json.loads(Path("work/placement/vma_place/profiles/types.json").read_text())      # the committed settings; the rough corners are FROM's
t["all"]["cut"]["rough"] = t["all"]["net_corners"]["folds"] = str(F / "rough-corners.json"); t["all"]["judge"]["scan_groups"] = t["all"]["verdict"]["scan_groups"] = str(R / "scan-groups.json"); (R / "types.json").write_text(json.dumps(t, indent=1))
P
say() { echo "$(date '+%H:%M:%S') $*"; }
say "start, commit $(cat "$RUN/commit.txt"), on top of $2"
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
