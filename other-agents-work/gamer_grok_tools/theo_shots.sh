#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
run(){ timeout 900 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_theo --quality=medium "$@" 2>&1 | grep -E "THEO_3D|saved|SCRIPT|ERROR: [^5]"; }
echo "A flag off $(date +%T)"; run --shots_base=149 --tag=_flagoff
echo "B flag on $(date +%T)"; run --theo3d --shots_base=155 --tag=_theo3d
echo "C flag on, hair shadow off $(date +%T)"; HERO_NO_HAIR_SHADOW=1 run --theo3d --shots_base=161 --tag=_nohairshadow
echo "THEO_DONE $(date +%T)"
