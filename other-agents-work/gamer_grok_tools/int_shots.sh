#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
for m in "--no-props --before --shots_base=168" "--shots_base=171"; do
timeout 900 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_interiors --quality=medium $m 2>&1 | grep -E "saved|SCRIPT|ERROR: [^53]"
done
echo "INT_DONE $(date +%T)"
