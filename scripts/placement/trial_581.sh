#!/bin/bash
# TRIAL, not a clean run: all 581 records on the site. Pass 1: the new records only, with downloads from the tile host; pass 2: all, no downloads.
#   VMA_MAIN=... scripts/placement/trial_581.sh IDS [workers]     IDS = comma-separated sheet ids of the new records
set -euo pipefail
cd "$(dirname "$0")/../.."; RUN=$PWD/work/placement/runs/all-581-trial; IDS=$1; J=${2:-4}; : "${VMA_MAIN:?}"
export PYTHONPATH=work/placement VMA_RESULTS=$RUN/results VMA_TYPES=$RUN/types.json VMA_TILE_CACHE=$HOME/Work/Projects/vma-indochine/.tile_cache/ocr VMA_FOLDS_FROM=$HOME/Work/Projects/vma-indochine
unset VMA_START VMA_IN_ENV VMA_DOWNLOAD
say() { echo "$(date '+%H:%M:%S') $*"; }
[ -e "$RUN/rough-corners.json" ] || { say "rough corners"; "$VMA_MAIN/work/ocr/.venv-train/bin/python" -m vma_place.rough_corners "$RUN/rough-corners.json"; }
[ -e "$VMA_TYPES" ] || python3 - "$RUN" <<'P'
import json, sys
from pathlib import Path
R = Path(sys.argv[1]); t = json.loads(Path("work/placement/vma_place/profiles/types.json").read_text())
t["all"]["cut"]["rough"] = t["all"]["net_corners"]["folds"] = str(R / "rough-corners.json"); t["all"]["judge"]["scan_groups"] = t["all"]["verdict"]["scan_groups"] = str(R / "scan-groups.json"); (R / "types.json").write_text(json.dumps(t, indent=1))
P
go() { e=$1; shift; for m in "$@"; do say "$m $e $PASS"; python3 -m vma_place.cli run "$m" --edition "$e" $ARGS || { c=$?; [ $c = 3 ] && say "  some sheets wait ($m $e)" || exit $c; }; done; }
for PASS in new all; do
  if [ $PASS = new ]; then ARGS="--sheets $IDS --download 20000"; else ARGS="--jobs $J"; fi
  go 1st cut type net_corners corners; go 2nd cut type net_corners corners
  say "scan groups"; python3 -m vma_place.scan_groups "$RUN/scan-groups.json"
  go 1st box_numbers verdict
  go 2nd strips ticks grades strip_text margin diagram corner_km km_box box_numbers scale place tick_labels check neighbours judge edges verdict
done
say "second look"; VMA_DOWNLOAD=20000 "$VMA_MAIN/work/ocr/.venv-train/bin/python" -W ignore -m vma_place.second_look "$RUN"
say "line check"; VMA_DOWNLOAD=20000 python3 -W ignore -m vma_place.line_check "$RUN" 1
python3 -m vma_place.cli status
python3 work/placement/score/table.py "$RUN" --write; say "finished"
