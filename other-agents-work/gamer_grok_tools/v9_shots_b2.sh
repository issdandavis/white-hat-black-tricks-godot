#!/bin/bash
cd /workspace/college-hacker-game/godot_slice
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
R="VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json"
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
timeout 900 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_v9_batch2 --shots_base=251 --quality=medium 2>&1 | grep -E "GULL|HERO_JULES|SCRIPT ERROR|at: res"
echo SHOTS_DONE $(date +%T)
