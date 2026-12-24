#!/bin/bash
cd /workspace/college-hacker-game/art-work/src/cutscenes
for spec in "lb3 1104 64 0.8888889" "lb4 2208 64 1.7777778"; do set -- $spec
  ASPECT=$4 /workspace/gamedev/bin/blender -b --python md_render.py -- $1 $2 $3 > /workspace/cs_moving_day_work/r2_$1.log 2>&1 && touch /workspace/cs_moving_day_work/passes/$1.r2done
  python3 md_finish.py $1
done
echo LB_REDO_DONE
