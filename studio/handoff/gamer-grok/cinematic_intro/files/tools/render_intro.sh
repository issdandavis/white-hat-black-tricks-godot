#!/bin/bash
# render_intro.sh [out_dir] -> intro.avi (Movie Maker, 30 fps, 1280x720) + intro.mp4 (ffmpeg). Software render: about 10-15 min.
OUT=${1:-/workspace/intro-cine-logs/movie}
PROJ=${PROJ:-/workspace/intro-cine}
mkdir -p "$OUT"
cd "$PROJ"
timeout 3600 xvfb-run -a -s "-screen 0 1280x1024x24" /workspace/gamedev/bin/godot --rendering-driver vulkan --resolution 1280x720 --path . --write-movie "$OUT/intro.avi" --fixed-fps 30 res://scenes/intro_cinematic.tscn -- --quality=medium > "$OUT/render.log" 2>&1
echo "godot rc=$?" >> "$OUT/render.log"
ffmpeg -y -loglevel error -i "$OUT/intro.avi" -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart "$OUT/intro.mp4" >> "$OUT/render.log" 2>&1
echo "ffmpeg rc=$? $(date)" >> "$OUT/render.log"
