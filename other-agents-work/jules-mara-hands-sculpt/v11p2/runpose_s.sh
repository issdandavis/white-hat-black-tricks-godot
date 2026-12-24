#!/bin/bash
# usage: runpose.sh char blend clip tn cfg outprefix [clay]
export PATH=/workspace/gamedev/bin:$PATH
cd /workspace/jules-mara-hands-sculpt/v11p2
c=$1; shift
blend=$1; clip=$2; tn=$3; cfg=$4; out=$5; mode=$6
S=pose_preview_v11s.py; [ "$mode" = clay ] && S=poseclay.py
blender -b --factory-startup -P $S -- $blend ../anim_out/${c}_tasks_cutscenes_v10.glb $clip $tn $cfg $out > ${out}.log 2>&1
echo done $out $?
