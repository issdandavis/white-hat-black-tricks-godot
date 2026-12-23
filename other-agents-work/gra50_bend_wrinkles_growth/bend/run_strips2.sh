#!/bin/bash
# re-render gesture + phone strips/videos with reframed cameras, one Blender at a time
cd /workspace/gra50_bend_wrinkles_growth
B=/workspace/gamedev/bin/blender; H=../jules-mara-hands-sculpt
rm -f bend/strips/ptest* bend/strips/gtest* bend/strips/qtest.png
for c in jules mara; do
 for v in v10 bend; do
   A=$H/anim_out/${c}_tasks_cutscenes_v10.glb; [ $v = bend ] && A=bend/${c}_tasks_cutscenes_v10_bend.glb
   $B -b --factory-startup -P bend/render_strip.py -- $H/exports/${c}_v10.glb $A talk_excited_explain bend/cfg/gest.json bend/strips/${c}_talk_excited_explain_${v} 6 strip > /dev/null 2>&1
   echo done $c gest $v $(date +%H:%M)
   $B -b --factory-startup -P bend/render_strip.py -- $H/exports/${c}_v10.glb $A check_phone_stand bend/cfg/phone_$c.json bend/strips/${c}_check_phone_stand_${v} 6 strip > /dev/null 2>&1
   echo done $c phone $v $(date +%H:%M)
 done
done
echo ALLDONE
