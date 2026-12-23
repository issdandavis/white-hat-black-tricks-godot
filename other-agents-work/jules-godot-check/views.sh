#!/bin/bash
# views.sh costume anim -> /tmp/gs/<costume>_views.png (front, 3/4, back)
cd /workspace/jules-godot-check
for v in "0 a" "40 b" "180 c"; do set -- $v; CHAR=jules COSTUME=$COS ANIM=$2 DIST=3.6 FOV=30 H=1.0 YAW=$1 OUT=${COS}_$2 xvfb-run -a godot --rendering-driver vulkan --rendering-method forward_plus --path . -s outfit_check.gd 2>&1 | grep -E "SCRIPT|ERROR|Parse"; done
