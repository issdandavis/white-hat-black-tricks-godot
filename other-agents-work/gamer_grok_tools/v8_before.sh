#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
timeout 900 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_campus --before --shots_base=174 --quality=medium 2>&1 | grep -E "saved|SCRIPT|ERROR: [^53]"
echo "BEFORE_DONE $(date +%T)"
