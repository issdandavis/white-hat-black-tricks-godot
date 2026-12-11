#!/bin/bash
set -e
cd /workspace/college-hacker-game/art-work/characters/3d
for b in jules_build_v3 mara_build theo_build; do
  c=${b%%_*}
  cp $b.blend _export_tmp_$c.blend
  /workspace/gamedev/bin/blender -b _export_tmp_$c.blend --python ../../src/char3d/s4c_export_v3.py > ../../src/char3d/_move/logs/export_$c.log 2>&1 || echo "EXPORT FAIL $c"
  rm -f _export_tmp_$c.blend _export_tmp_$c.blend1
  grep -E "EXPORTED|ABORT" ../../src/char3d/_move/logs/export_$c.log
  python3 ../../src/char3d/s12_glb_alpha_fix.py $c.glb | tail -2
done
echo ALLDONE
