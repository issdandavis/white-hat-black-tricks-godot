#!/bin/bash
# usage: runall.sh kind char blend cfg outprefix [clay]
export PATH=/workspace/gamedev/bin:$PATH
cd /workspace/jules-mara-hands-sculpt
kind=$1; c=$2; blend=$3; cfg=$4; out=$5; mode=$6
case $kind in
 gest) clip=talk_excited_explain; S=v11p2/pose_preview_v11.py; [ "$mode" = clay ] && S=v11p2/poseclay.py
   blender -b --factory-startup -P $S -- v11p2/$blend anim_out/${c}_tasks_cutscenes_v10.glb $clip 0.5 v11p2/$cfg $out > ${out}.log 2>&1;;
 type) clip=type_laptop_desk; S=v11p2/pose_preview_v11.py; [ "$mode" = clay ] && S=v11p2/poseclay.py
   blender -b --factory-startup -P $S -- v11p2/$blend anim_out/${c}_tasks_cutscenes_v10.glb $clip 0.5 v11p2/$cfg $out > ${out}.log 2>&1;;
 phone) clip=check_phone_stand
   blender -b --factory-startup -P v10/phone_place_v10.py -- v11p2/$blend anim_out/${c}_tasks_cutscenes_v10.glb $clip 0.5 v11p2/$cfg $out render > ${out}.log 2>&1;;
esac
echo done $out $?
