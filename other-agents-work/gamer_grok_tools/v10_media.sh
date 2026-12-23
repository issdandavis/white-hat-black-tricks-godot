#!/bin/bash
cd /workspace/gamer_grok_tools
bash v10_loco_movie.sh
bash v10_movie.sh
cd /workspace/college-hacker-game/godot_slice
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_v10 --quality=medium 2>&1 | grep -E "SCRIPT ERROR|at: res" | head
echo "MEDIA_DONE $(date +%T)"
