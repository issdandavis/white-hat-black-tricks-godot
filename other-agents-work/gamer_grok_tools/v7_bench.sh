#!/bin/bash
T=/workspace/gamer_grok_tools
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
sleep 45
for round in 1 2; do
for cfg in "2:--no-hero" "2:" "6:--no-hero" "6:"; do
  n=${cfg%%:*}; f=${cfg#*:}; tag=hero; [ -n "$f" ] && tag=nohero
  echo "BENCH r$round cast=$n $tag start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
  timeout 1200 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --bench_close --cast=$n --quality=medium $f > $T/bc_r${round}_${n}_$tag.log 2>&1
  echo "end $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
  grep BENCH_CLOSE $T/bc_r${round}_${n}_$tag.log | cut -c1-500
done
done
echo "V7BENCH_DONE $(date +%T)"
