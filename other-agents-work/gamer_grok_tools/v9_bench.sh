#!/bin/bash
cd /workspace/college-hacker-game/godot_slice
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
for extra in "" "--no-outskirts"; do
  echo "bench $extra start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
  VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --bench_v9 $extra --frames=90 --tiers=medium,high --quality=medium 2>&1 | grep -E "BENCH_V9|SCRIPT ERROR|at: res"
done
echo "BENCH_DONE $(date +%T)"
