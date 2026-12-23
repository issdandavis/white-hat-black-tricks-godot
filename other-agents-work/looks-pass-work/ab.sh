#!/bin/bash
# A/B timing: ab.sh <tag> <quality> <spots> [extra args]
cd /workspace/college-hacker-game/godot_slice
T=$1; Q=$2; S=$3; shift 3
bash tools/looks_pass/run_times.sh ab_$T $Q --looks_times_only --looks_only=$S "$@"
grep -a LOOKS_SPOT /workspace/college-hacker-game/renders/looks_pass/ab_$T/godot_$Q.log | cut -c1-140
