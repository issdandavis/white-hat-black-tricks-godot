#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --fixed-fps 60 --resolution 1280x720 --path . -s res://tools/agent_client/touch_controls_check.gd -- --day1 --touch-ui --stills --quality=medium
echo "TOUCH_STILLS_DONE exit $? $(date +%T)"
