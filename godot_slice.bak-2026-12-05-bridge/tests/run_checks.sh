#!/usr/bin/env bash
# Headless checks for the Godot slice (run on the bot box or any Linux with Godot 4.7).
set -e
cd "$(dirname "$0")/.."
GODOT=${GODOT:-godot}
$GODOT --headless --path . --import
# --quit-after is a safety net: a script parse error would otherwise hang --smoke forever
out=$($GODOT --headless --path . --quit-after 6000 res://scenes/main.tscn -- --smoke 2>&1) || true
echo "$out" | grep -E "SMOKE|FAIL" || true
echo "$out" | grep -q "SMOKE OK" || { echo "SMOKE FAILED"; exit 1; }
$GODOT --headless --path . --quit-after 300 res://scenes/intro.tscn
python3 tools/scale_audit.py   # v6: real-world scale spec (scripts/art_direction.gd)
echo "ALL CHECKS PASSED"
