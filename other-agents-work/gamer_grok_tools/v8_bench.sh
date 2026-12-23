#!/bin/bash
# v8 campus bench: crowd on/off, two rounds each, alternating. Load average logged per run.
cd /workspace/college-hacker-game/godot_slice
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
for r in 1 2; do
  for f in "" "--no-crowd"; do
    echo "round $r flag='$f' start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
    VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 600 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --bench_campus $f --quality=medium 2>&1 | grep BENCH_CAMPUS
  done
done
echo "BENCH_DONE $(date +%T)"
