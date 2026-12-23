#!/bin/bash
cd /workspace/gra50_bend_wrinkles_growth
B=/workspace/gamedev/bin/blender; H=../jules-mara-hands-sculpt
for c in jules mara; do for clip in type_laptop_desk talk_excited_explain check_phone_stand; do
  case $clip in type_laptop_desk) cfg=bend/cfg/type.json;; talk_excited_explain) cfg=bend/cfg/gest.json; [ $c = mara ] && cfg=bend/cfg/gest_mara.json;; *) cfg=bend/cfg/phone_$c.json;; esac
  for v in v10 bend; do
   A=$H/anim_out/${c}_tasks_cutscenes_v10.glb; [ $v = bend ] && A=bend/${c}_tasks_cutscenes_v10_bend.glb
   $B -b --factory-startup -P bend/render_strip.py -- $H/exports/${c}_v10.glb $A $clip $cfg bend/video/${c}_${clip}_${v} 0 video > /dev/null 2>&1
   echo done $c $clip $v $(date +%H:%M)
  done
done; done
echo ALLDONE
