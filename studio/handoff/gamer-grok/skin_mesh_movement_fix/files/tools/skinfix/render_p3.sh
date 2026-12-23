#!/bin/bash
# render_p3.sh <char|cast> <outdir> [shots] : Pass 3 renders (Vulkan Forward+, xvfb). PROJ= overrides the project
# (the "before" set renders through /workspace/slice-skinfix-merge = pass 2). env passthrough: HSKIN_DBG HIDE TAG EXTRA
cd ${PROJ:-/workspace/slice-skinfix-check}
mkdir -p "$2" /tmp/p3
LOG=/tmp/p3/log_$1_$(basename $2)$TAG.txt
SCRIPT=tools/skinfix/shot.gd; [ "$1" = cast ] && SCRIPT=tools/skinfix/lineup.gd
CHAR=$1 OUTDIR=$2 SHOTS=$3 timeout 1200 xvfb-run -a -s "-screen 0 1280x1024x24" /workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --rendering-driver vulkan --rendering-method forward_plus --resolution 960x720 --path . -s $SCRIPT -- --quality=high $EXTRA > $LOG 2>&1
grep -E "Vulkan|OpenGL|SHOT_OK|ERROR|SCRIPT" $LOG | head -20
