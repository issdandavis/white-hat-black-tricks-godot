#!/bin/bash
# final renders, round 3. args: list file. Each line: shot width samples aspect. Marker passes/<shot>.r3done
cd /workspace/college-hacker-game/art-work/src/cutscenes
while read s w n a; do
  [ -z "$s" ] && continue
  if [ -f /workspace/cs_moving_day_work/passes/${s}.r3done ]; then echo "skip $s"; continue; fi
  echo "== $s $(date +%H:%M:%S)"
  ASPECT=$a TAG=$s /workspace/gamedev/bin/blender -b --python md_render.py -- $s $w $n > /workspace/cs_moving_day_work/r3_$s.log 2>&1 && touch /workspace/cs_moving_day_work/passes/${s}.r3done
  grep -E "Error|Traceback" /workspace/cs_moving_day_work/r3_$s.log | head -3
done < $1
echo "LIST $1 DONE $(date +%H:%M:%S)"
