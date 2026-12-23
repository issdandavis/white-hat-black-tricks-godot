#!/bin/bash
# install the pass-5 glbs + the PNGs Godot would not overwrite into the scratch copy, then reimport
S=/workspace/slice-skinfix-check; T=/tmp/p5/tex
for c in jules mara; do
  cp /tmp/p5/glb/$c.glb $S/assets/characters/$c/
  cp $T/$c"_face_albedo.png" $S/assets/characters/$c/$c"_"$c"_face_albedo.png"
  cp $T/$c"_brow_rgba.png" $S/assets/characters/$c/$c"_"$c"_brow_rgba.png"
done
cp $T/mara_hair_albedo.png $S/assets/characters/mara/mara_mara_hair_albedo.png
cd $S && timeout 900 xvfb-run -a /workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . --import > /tmp/p5/import.log 2>&1
grep -E "ERROR|SCRIPT ERROR" /tmp/p5/import.log | head -5; echo INSTALL_DONE
