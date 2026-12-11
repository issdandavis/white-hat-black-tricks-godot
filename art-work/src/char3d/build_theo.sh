#!/bin/bash
# Theo* (3A): rebuild the whole character from nothing. Needs /workspace/gamedev/bin (blender, godot).
# Look is a Graphy 2 proposal, PEYTON TO REVIEW. Each step saves characters/3d/theo_build.blend.
cd /workspace/college-hacker-game/art-work/src/char3d
B=/workspace/gamedev/bin/blender; F=../../characters/3d/theo_build.blend
run(){ $B -b $F --python "$@" 2>&1 | grep -E "^(FACE|FIX|SHOES|SCULPT|FOLLOW|SKIN|FOLDS|FOLD |HAIR|STRIPS|WROTE|EXPORTED|MASK|NORMAL|OK|POSE|ANIM|CLIP|SAVED|THEO_|WRIST|LACE|HAIRMAT|FACE_UV|BAKE)|Error|Traceback|assert|missing| File \"" ; }
python3 gen_textures_theo.py
python3 gen_hair_textures_v3.py theo && python3 hair_edge_fade.py ../../characters/3d/textures/theo_hair_cards_rgba.png
cp ../../characters/3d/textures/jules_brow_strand_rgba.png ../../characters/3d/textures/theo_brow_strand_rgba.png
$B -b --python s2t_build_theo.py 2>&1 | grep -E "THEO_|WRIST|HEIGHT|SHAPEKEYS|MISSING|Error|Traceback|SAVED| File \""
run runfor.py -- s5b_shoes.py Theo "z < 0.115=>z < 0.07"
run runfor.py -- s5d_soles.py Theo
run runfor.py -- s9b_shoes.py Theo "[0.112, 0.118, 0.105, 0.066, 0.044, 0.032, 0.014]=>[0.074, 0.080, 0.072, 0.056, 0.042, 0.032, 0.014]"
run s7t_sculpt_theo.py
run s7c_skin_rough_theo.py
run s9t_folds_theo.py
run s9t_laces_theo.py
run s8t_hair_theo.py
run s16_hair_mat_v3.py
run s10_anim.py -- idle idle_relaxed walk run
run s15_face_texture.py
cp $F ../../characters/3d/theo_export_tmp.blend
$B -b ../../characters/3d/theo_export_tmp.blend --python s4c_export_v3.py 2>&1 | grep -E "EXPORTED|Error|Traceback| line "
rm -f ../../characters/3d/theo_export_tmp.blend*
python3 s12_glb_alpha_fix.py ../../characters/3d/theo.glb
exit 0
