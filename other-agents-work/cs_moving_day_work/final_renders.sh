#!/bin/bash
cd /workspace/college-hacker-game/art-work/src/cutscenes
B=/workspace/gamedev/bin/blender
for spec in "bg 2208 80" "p1 2208 80" "p6 2208 80" "p8 2208 96" "p6face 1400 64"; do
  set -- $spec
  echo "== $1" ; $B -b --python md_render.py -- $1 $2 $3 2>&1 | grep -E "Error|Traceback|WROTE|META" 
done
echo ALL_DONE
