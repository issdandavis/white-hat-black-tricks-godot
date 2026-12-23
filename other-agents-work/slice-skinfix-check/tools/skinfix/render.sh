#!/bin/bash
# render.sh <char> <outdir> [shots]  -> renders through the scratch slice (xvfb + llvmpipe)
cd "${PROJ:-/workspace/slice-skinfix-merge}"
mkdir -p "$2"
HSKIN_DBG=${HSKIN_DBG:-} HIDE=${HIDE:-} TAG=${TAG:-} CHAR=$1 OUTDIR=$2 SHOTS=${3:-} timeout 900 xvfb-run -a -s "-screen 0 1280x1024x24" /workspace/gamedev/bin/godot --rendering-driver vulkan --resolution 960x720 --path . -s tools/skinfix/shot.gd -- --quality=high ${EXTRA:-} 2>&1 | grep -E "SHOT_OK|ERROR|WARNING|SCRIPT" | head -40
