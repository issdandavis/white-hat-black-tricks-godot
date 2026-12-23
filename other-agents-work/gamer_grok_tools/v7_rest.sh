#!/bin/bash
T=/workspace/gamer_grok_tools
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
mkdir -p ../renders/work
echo "shots start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --shots_v7 --shots_base=138 --quality=medium 2>&1 | grep -E "saved|SCRIPT|ERROR: [^5]"
echo "SHOTS_OK $(date +%T)"
timeout 2400 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . --write-movie ../renders/work/v7.avi --fixed-fps 30 --resolution 1280x720 res://scenes/main.tscn -- --movie_v7 --quality=medium > /tmp/gg_movie_v7.log 2>&1
echo "movie frames done $(date +%T)"
ffmpeg -y -loglevel error -i ../renders/work/v7.avi -c:v libx264 -pix_fmt yuv420p -crf 20 -an ../renders/unpacking_and_hearing_v7.mp4 && rm -f ../renders/work/v7.avi
ls -la ../renders/unpacking_and_hearing_v7.mp4
echo "MOVIE_DONE $(date +%T)"
for cfg in "2 --no-hero" "2 " "6 --no-hero" "6 "; do
  set -- $cfg; n=$1; shift
  echo "BENCH cast=$n flags=[$*] start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
  timeout 1200 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --bench_close --cast=$n --quality=medium $* > $T/bench_close_$n$( [ -n "$*" ] && echo _nohero ).log 2>&1
  echo "exit $? end $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
  grep BENCH_CLOSE $T/bench_close_$n*.log | tail -1
done
echo "V7REST_DONE $(date +%T)"
