#!/bin/bash
# dev.sh shot [width] [samples] [aspect] -> low-res test under tag d_<shot>; prints the preview file
cd /workspace/college-hacker-game/art-work/src/cutscenes
ASPECT=${4:-1.7777778} TAG=d_$1 /workspace/gamedev/bin/blender -b --python md_render.py -- $1 ${2:-640} ${3:-16} > /workspace/cs_moving_day_work/dev_$1.log 2>&1
grep -E "Error|Traceback|line [0-9]+" /workspace/cs_moving_day_work/dev_$1.log | head -8
python3 md_preview.py d_$1 >/dev/null 2>&1; echo "$1 -> $(ls -t /workspace/cs_moving_day_work/renders | grep d_$1_raw | head -1)"
