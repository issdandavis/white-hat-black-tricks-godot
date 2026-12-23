#!/bin/bash
# Looks pass stills + frame times. Usage: run_shots.sh <tag>   (before | after)
# High stills use --no-soft-caps so SDFGI/SSIL/SSR/volumetric fog are on as on a real GPU.
TAG=${1:-before}
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
S=/workspace/college-hacker-game/godot_slice
L=/workspace/college-hacker-game/renders/looks_pass/$TAG
mkdir -p "$L"
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
run() {  # $1 = quality, $2 = extra
  timeout 4500 xvfb-run -a -s "-screen 0 1920x1080x24" $B --path $S --rendering-driver vulkan --resolution 1920x1080 res://scenes/main.tscn -- --shots_looks --looks_tag=$TAG --quality=$1 $2 > "$L/godot_$1.log" 2>&1
  echo "$1 exit=$?"
}
run high "--no-soft-caps --looks_warm=25 --looks_frames=40"
run medium --looks_times_only
run low --looks_times_only
echo RUN_SHOTS_DONE
