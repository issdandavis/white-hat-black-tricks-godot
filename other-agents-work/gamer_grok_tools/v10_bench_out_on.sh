#!/bin/bash
cd /workspace/college-hacker-game/godot_slice
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
echo "bench out_on start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --bench_v9 --frames=90 --quality=medium > /tmp/v10_bench_out_on.log 2>&1
echo "godot exit $? $(date +%T)"
grep -E "BENCH_V9|SCRIPT ERROR|Parse Error|BENCH_FAILED|BENCH_DONE" /tmp/v10_bench_out_on.log | head -40
echo "OUT_ON_DONE $(date +%T)"
