#!/usr/bin/env bash
# Headless checks for the Godot slice (run on the bot box or any Linux with Godot 4.7).
set -e
cd "$(dirname "$0")/.."
GODOT=${GODOT:-godot}
$GODOT --headless --path . --import
# --quit-after is a safety net: a script parse error would otherwise hang --smoke forever
out=$($GODOT --headless --path . --quit-after 6000 res://scenes/main.tscn -- --smoke 2>&1) || true
echo "$out" | grep -E "SMOKE|FAIL" || true
echo "$out" | grep -q "^SMOKE OK" || { echo "SMOKE FAILED"; exit 1; }
$GODOT --headless --path . --quit-after 300 res://scenes/intro.tscn
# A timed-out SceneTree can exit with code 0. Require its completion line, too.
check_scene() {
    local script="$1" marker="$2" log
    shift 2
    if ! log=$("$GODOT" --headless --path . --fixed-fps 60 --quit-after 18000 -s "res://tools/$script.gd" -- --default-input "$@" 2>&1) ||
       grep -q 'SCRIPT ERROR' <<< "$log" || ! grep -q "^$marker PASS " <<< "$log"; then
        echo "$log"
        exit 1
    fi
    grep "^$marker PASS " <<< "$log"
}
check_scene skills_activity_check SKILLS_ACTIVITY_CHECK
check_scene skills_pause_check SKILLS_PAUSE_CHECK --day1
# This input replay uses a 15 fps decision cadence and 60 Hz vehicle physics.
if ! play=$("$GODOT" --headless --path . --fixed-fps 15 --quit-after 1500 -s res://tools/harbornet_play.gd -- --default-input --day1 2>&1) ||
   grep -Eq 'SCRIPT ERROR|ObjectDB instances were leaked|resources still in use|RID allocations' <<< "$play" ||
   ! grep -q '^HARBORNET PASS ' <<< "$play"; then
    echo "$play"
    exit 1
fi
grep '^HARBORNET PASS ' <<< "$play"
check_scene skate_slopes_check SKATE_SLOPES_CHECK --no-hero
check_scene agent_client/skate_hooks_check SKATE_HOOKS_CHECK
python3 tools/scale_audit.py   # v6: real-world scale spec (scripts/art_direction.gd)
echo "ALL CHECKS PASSED"
