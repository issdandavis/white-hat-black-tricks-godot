#!/bin/bash
cd /workspace/college-hacker-game/godot_slice
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
echo "movie start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
mkdir -p ../renders/work
LOG=../renders/work/v10_movie_godot.log
VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 1800 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn --write-movie ../renders/work/v10.avi --fixed-fps 30 --resolution 1280x720 -- --movie_v10 --quality=medium > "$LOG" 2>&1
echo "godot exit $? $(date +%T)"
grep -E "SCRIPT ERROR|Parse Error|MOVIE_BEAT|at: res" "$LOG" | head -40
cd ../renders && ffmpeg -y -loglevel error -i work/v10.avi -c:v libx264 -pix_fmt yuv420p -crf 20 -an v10_first_day.mp4 && rm -f work/v10.avi
ls -la v10_first_day.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 v10_first_day.mp4
echo "MOVIE_DONE $(date +%T)"
