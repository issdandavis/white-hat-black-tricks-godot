#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
mkdir -p ../renders/work
echo "movie start $(date +%T)"
timeout 2400 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . --write-movie ../renders/work/faces.avi --fixed-fps 30 --resolution 1280x720 res://scenes/main.tscn -- --movie_faces --quality=medium > /tmp/gg_movie_faces.log 2>&1
echo "frames done $(date +%T)"
ffmpeg -y -loglevel error -i ../renders/work/faces.avi -c:v libx264 -pix_fmt yuv420p -crf 20 -an ../renders/jules_mara_faces_v6.mp4 && rm -f ../renders/work/faces.avi
ls -la ../renders/jules_mara_faces_v6.mp4
echo "MOVIE_DONE $(date +%T)"
