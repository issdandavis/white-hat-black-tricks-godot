#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
echo "start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_chars --shots_base=127 --quality=medium 2>&1 | grep -v -E "leak|in use|Paged" | tail -20
echo "chars done $(date +%T)"
timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_photo --quality=medium 2>&1 | grep -v -E "leak|in use|Paged" | tail -20
echo "SHOTS_DONE $(date +%T)"
