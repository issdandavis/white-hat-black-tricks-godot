#!/bin/bash
# usage: runphone_spread.sh char blend cfg outprefix
export PATH=/workspace/gamedev/bin:$PATH
cd /workspace/jules-mara-hands-sculpt
c=$1; blend=$2; cfg=$3; out=$4
blender -b --factory-startup -P v11p2/phone_place_spread.py -- v11p2/$blend anim_out/${c}_tasks_cutscenes_v10.glb check_phone_stand 0.5 v11p2/$cfg $out render > v11p2/${out}.log 2>&1
echo done $out $?
