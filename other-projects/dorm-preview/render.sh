#!/bin/bash
# render.sh [shots]  -> shots/*.png  (Godot 4.7.2 Forward+ Vulkan under xvfb)
cd /workspace/dorm-preview
G=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
timeout 900 $G --headless --path . --import > /tmp/dorm_import.log 2>&1
OUTDIR=res://shots SHOTS=$1 timeout 1200 xvfb-run -a -s "-screen 0 1280x720x24" $G --rendering-driver vulkan --rendering-method forward_plus --resolution 1280x720 --path . > /tmp/dorm_render.log 2>&1
grep -E "Vulkan|SHOT_OK|ERROR|SCRIPT|SCENE_TRIS|NODE |BENCH_AABB|ERRORS|WARNING" /tmp/dorm_render.log | head -40
