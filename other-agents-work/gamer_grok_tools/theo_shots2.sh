#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
echo "start $(date +%T)"
timeout 900 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_theo --theo3d --hobby --shots_base=157 --tag=_theo3d --quality=medium 2>&1 | grep -E "THEO_3D|saved|SCRIPT|ERROR: [^53]"
echo "THEO2_DONE $(date +%T)"
