#!/usr/bin/env bash
# Check one hand sculpt end to end: copy it out of the sculpt folder, export the hands,
# score them (right and left), and rebuild the summary table.
# Usage: ./run_check.sh /workspace/jules-mara-hands-sculpt/<file>.blend [name]
# Never writes into the sculpt folder; cp only reads it.
set -euo pipefail
SRC="$1"
NAME="${2:-$(basename "$SRC" .blend)}"
KIT=/workspace/graphy_mesh_toolkit
BL=/workspace/gamedev/bin/blender
cd "$KIT"
if [ "$(readlink -f "$SRC")" != "$(readlink -f "inputs/$NAME.blend")" ]; then
  cp -p "$SRC" "inputs/$NAME.blend"
fi
"$BL" -b "inputs/$NAME.blend" -P scripts/export_hands.py -- "inputs/$NAME.blend" "inputs/$NAME.hands.npz" 2>&1 | grep -E '^HAND|WROTE|Error' || true
python3 scripts/measure_hand.py "inputs/$NAME.hands.npz" --name "$NAME"
python3 scripts/measure_hand.py "inputs/$NAME.hands.npz" --name "${NAME}_left" --side l > /dev/null
python3 scripts/summary_table.py > /dev/null
echo "summary: $KIT/reports/SUMMARY.md"
