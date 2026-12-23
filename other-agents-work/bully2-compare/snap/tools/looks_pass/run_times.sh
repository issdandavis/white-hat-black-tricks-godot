#!/bin/bash
# One timing pass (no stills) at one quality. Usage: run_times.sh <tag> <quality> [extra args]
TAG=$1; Q=$2; shift 2
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
S=/workspace/college-hacker-game/godot_slice
L=/workspace/college-hacker-game/renders/looks_pass/$TAG
mkdir -p "$L"
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
timeout 1500 xvfb-run -a -s "-screen 0 1920x1080x24" $B --path $S --rendering-driver vulkan --resolution 1920x1080 res://scenes/main.tscn -- --shots_looks --looks_tag=$TAG --quality=$Q "$@" > "$L/godot_$Q.log" 2>&1
echo "$Q exit=$?"
