#!/bin/bash
# final renders, round 2. Each line: shot width samples aspect
cd /workspace/college-hacker-game/art-work/src/cutscenes
while read s w n a; do
  [ -z "$s" ] && continue
  if [ -f /workspace/cs_moving_day_work/passes/${s}_image.npy ] && [ -f /workspace/cs_moving_day_work/passes/${s}.r2done ]; then echo "skip $s"; continue; fi
  echo "== $s $(date +%H:%M:%S)"
  ASPECT=$a /workspace/gamedev/bin/blender -b --python md_render.py -- $s $w $n > /workspace/cs_moving_day_work/r2_$s.log 2>&1 && touch /workspace/cs_moving_day_work/passes/${s}.r2done
  grep -E "Error|Traceback" /workspace/cs_moving_day_work/r2_$s.log | head -3
done <<LIST
p6 2208 64 1.7777778
p6m 900 64 1.0
p6j 900 64 1.0
p2 2208 64 1.7777778
p3a 1104 64 0.8888889
p3b 1104 64 0.8888889
p4 2208 64 1.7777778
p5 2208 64 1.7777778
p7 2208 64 1.7777778
lb_bg 2208 64 1.7777778
lb1 2208 64 1.7777778
lb2 2208 64 1.7777778
lb3 1104 64 0.8888889
lb4 2208 64 1.7777778
LIST
echo R2_ALL_DONE $(date +%H:%M:%S)
