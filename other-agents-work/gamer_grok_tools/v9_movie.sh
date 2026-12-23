#!/bin/bash
cd /workspace/college-hacker-game/godot_slice
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
echo "movie start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
mkdir -p ../renders/work
VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 3000 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn --write-movie ../renders/work/v9.avi --fixed-fps 30 --resolution 1280x720 -- --movie_v9 --quality=medium 2>&1 | grep -E "SCRIPT ERROR|at: res" | head
cd ../renders && ffmpeg -y -loglevel error -i work/v9.avi -c:v libx264 -pix_fmt yuv420p -crf 20 -an v9_skyforge_range_and_outskirts.mp4 && rm -f work/v9.avi
ls -la v9_skyforge_range_and_outskirts.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 v9_skyforge_range_and_outskirts.mp4
echo "MOVIE_DONE $(date +%T)"
