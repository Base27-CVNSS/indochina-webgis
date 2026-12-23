#!/bin/bash
# Every number, table file and figure of the paper from the final run and its one measure (work/placement/score/final-measure/measure.json).
#   VMA_MAIN=~/Work/Projects/vma-fresh-run/main scripts/placement/paper_numbers.sh        a few minutes; downloads nothing
# Before it, once per run: score/final-measure/chain.py positions, read, plant, score (about 50 min), and the measured shift
# written to vma_place/profiles/series.json (published_shift_m).
set -euo pipefail
cd "$(dirname "$0")/../.."; : "${VMA_MAIN:?set VMA_MAIN}"; export VMA_MAIN
J=docs/paper-placement/journal; R=$PWD/work/placement/runs/modules-2026-12-23-a; F=work/placement/score/final-measure
export PYTHONPATH=$PWD/work/placement:$PWD/work/placement/score:$PWD/scripts/indochine100k:$PWD/scripts/placement:$PWD/scripts/_retired/indochine100k:$PWD/$J
python3 -c "
import json
a = json.load(open('$F/measure.json'))['summary']['shift']; b = json.load(open('work/placement/vma_place/profiles/series.json'))['published_shift_m']
assert a == b, f'the measured shift is {a}, series.json has {b}'"
q() { local l=$F/log-$(basename "$1" .py).txt; echo "== $1"; python3 -W ignore "$@" > "$l" 2>&1 || { tail -5 "$l"; exit 1; }; }
q $J/results_numbers.py; q $J/ground_points.py; q $J/region.py; q $F/stats.py; (export PYTHONPATH=$PYTHONPATH:$PWD/work/placement/score/auto-measure:$PWD/$F; q $F/apart.py); q $J/sources.py; q $F/neigh.py
q $J/fig1.py; q $J/fig2.py; q $J/fig_checks.py; q $J/fig_series.py; q $J/fig_map.py; q $J/fig_spread.py
(export VMA_RESULTS=$R/results VMA_TYPES=$R/types.json; q $J/fig_sheets.py)
[ -e $J/manuscript.md ] || { echo 'numbers and figures rebuilt; the text of the paper is not in this copy, so its checks are skipped'; exit 0; }
(cd $J && python3 check_text.py) || true
python3 docs/paper-placement/review-2026-12-22-r15/checks.py | tail -12; python3 docs/paper-placement/review-2026-12-22-r15/checks_supplement.py | tail -8
