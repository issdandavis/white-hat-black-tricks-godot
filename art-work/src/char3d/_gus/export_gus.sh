#!/bin/bash
# Safe export: copy inside characters/3d (relative texture paths), s4c aborts on any missing texture, delete the copy, then the glb post-fix.
cd /workspace/college-hacker-game/art-work/src/char3d
B=/workspace/gamedev/bin/blender
cp ../../characters/3d/gus_build.blend ../../characters/3d/gus_export_tmp.blend
$B -b ../../characters/3d/gus_export_tmp.blend --python s4c_export_v3.py 2>&1 | grep -E "EXPORTED|ABORT|Error|Traceback| line "
rm -f ../../characters/3d/gus_export_tmp.blend*
python3 s12_glb_alpha_fix.py ../../characters/3d/gus.glb
