#!/bin/bash
cd /workspace/gamer_grok_tools
bash v10_movie.sh
cd /workspace/college-hacker-game/godot_slice
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 900 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_v10_cutscene --quality=medium 2>&1 | grep -E "SCRIPT ERROR|at: res" | head
echo "MEDIA2_DONE $(date +%T)"
cd /workspace/college-hacker-game/godot_slice && python3 tools/godot_runs/run.py v9_bench --log-dir /tmp/hbt-logs > /workspace/gamer_grok_tools/v10_bench_AFTER.log 2>&1
echo "BENCH_DONE $(date +%T)"
