#!/bin/bash
# Load work/placement/publish-final/new to the site (or undo). Dry unless the second word is apply. Writes need Tuệ's yes.
#   scripts/placement/load_final.sh new|undo [apply]
set -euo pipefail
cd "$(dirname "$0")/../.."; D=work/placement/publish-final; K=$1; A=${2:-dry}; L=$D/logs-$K-$A; mkdir -p "$L"; rm -f "$L"/*
ls $D/$K/*.json | split -l 97 - "$L/list-"; E=${VMA_ENV:-$HOME/Work/Projects/vietnam-map-archive/.env}; X=(); [ "$A" = apply ] && { X=(--apply); export VMA_ALLOW_WRITES=1; }
for l in "$L"/list-*; do
  node --env-file="$E" --import ./scripts/indochine100k/guard_readonly_561.mjs scripts/georef_write.mjs ${X[@]+"${X[@]}"} --replace-public --origin pipeline --method printed-corners \
    --method-ref "vma-place run modules-2026-12-23-a, corners tied to the grid" --datum "Bonne (Clarke 1880), +505 m E -13 m S" $(cat "$l") > "$l.log" 2>&1 &
done; wait || true
grep -h "refused$\|REFUSED\|Error" "$L"/*.log || true
