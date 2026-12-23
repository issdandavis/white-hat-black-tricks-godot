#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
echo "before start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_v7 --no-props --before --shots_base=134 --quality=medium 2>&1 | grep -E "saved|SCRIPT|ERROR: [^5]" | head -20
echo "after start $(date +%T)"
timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_v7 --shots_base=138 --quality=medium 2>&1 | grep -E "saved|SCRIPT|ERROR: [^5]" | head -30
echo "V7SHOTS_DONE $(date +%T)"
