#!/bin/bash
# quick render: q.sh shot width samples
cd /workspace/college-hacker-game/art-work/src/cutscenes
/workspace/gamedev/bin/blender -b --python md_render.py -- $1 ${2:-640} ${3:-12} 2>&1 | grep -E "Error|Traceback|File \"|line [0-9]" | head
python3 md_preview.py $1
ls -t /workspace/cs_moving_day_work/renders | head -1
