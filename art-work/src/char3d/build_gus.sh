#!/bin/bash
# Gus* (the last-bus driver): rebuild the whole character from nothing. Needs /workspace/gamedev/bin (blender, godot).
# Look is a Graphy 2 proposal (Dec 9, 2026), PEYTON TO REVIEW. Each step saves characters/3d/gus_build.blend.
cd /workspace/college-hacker-game/art-work/src/char3d
B=/workspace/gamedev/bin/blender; F=../../characters/3d/gus_build.blend
run(){ $B -b $F --python "$@" 2>&1 | grep -E "^(FACE|FIX|SHOES|SCULPT|FOLLOW|SKIN|FOLDS|FOLD |HAIR|STRIPS|WROTE|EXPORTED|MASK|NORMAL|OK|POSE|ANIM|CLIP|SAVED|GUS_|WRIST|LACE|HAIRMAT|FACE_UV|BAKE|MUSTACHE)|Error|Traceback|assert|missing| File \"" ; }
python3 gen_textures_gus.py
python3 _gus/mk_s2g.py
$B -b --python s2g_build_gus.py 2>&1 | grep -E "GUS_|WRIST|HEIGHT|SHAPEKEYS|MISSING|MUSTACHE|Error|Traceback|SAVED| File \""
run runfor.py -- s5b_shoes.py Gus "z < 0.115=>z < 0.07"
run runfor.py -- s5d_soles.py Gus
run runfor.py -- s9b_shoes.py Gus "[0.112, 0.118, 0.105, 0.066, 0.044, 0.032, 0.014]=>[0.074, 0.080, 0.072, 0.056, 0.042, 0.032, 0.014]"
run s5g_sole_colour.py
run s7g_sculpt_gus.py
run s7c_skin_rough_gus.py
run s10_anim.py -- idle idle_relaxed walk run
run s15_face_texture.py
exit 0
