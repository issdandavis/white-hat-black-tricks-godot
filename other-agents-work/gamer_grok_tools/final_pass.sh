#!/bin/bash
T=/workspace/gamer_grok_tools
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_photo --quality=medium 2>&1 | grep saved
echo "SHOTS2_DONE $(date +%T)"
for mode in "--no-hero" "" ; do
  echo "MODE [$mode] start $(date +%T) load: $(cut -d' ' -f1-3 /proc/loadavg)"
  timeout 1200 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --bench --quality=medium $mode 2>&1 | grep BENCH
done
echo "FINAL_DONE $(date +%T) load: $(cut -d' ' -f1-3 /proc/loadavg)"
