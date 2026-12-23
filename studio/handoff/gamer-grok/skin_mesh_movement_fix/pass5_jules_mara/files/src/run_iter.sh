#!/bin/bash
# full pass-5 build: head -> dump -> paint -> brows -> final glb, install, render TAG with SHOTS
P3=/workspace/college-hacker-game/studio/handoff/gamer-grok/skin_mesh_movement_fix/files/assets/characters
P4B=/workspace/college-hacker-game/art-work/src/skinfix_dec16_p4/backup_p3
B=/workspace/gamedev/tools/blender/blender-5.3.0-linux-x64/blender
cd /workspace/college-hacker-game/art-work/src/skinfix_dec16_p5
for c in jules mara; do (
  $B -b --python fix_p5.py -- $P3/$c/$c.glb /tmp/p5/glb/$c.glb $c /tmp/p5/rep_$c.json > /tmp/p5/fix_$c.log 2>&1
  $B -b --python bake_dump.py -- /tmp/p5/glb/$c.glb $c /tmp/p5/bd_$c.npz > /dev/null 2>&1
  python3 brow_p5.py $c /tmp/p5/tex/$c"_brow_rgba.png"
  python3 paint_p5.py $c /tmp/p5/bd_$c.npz $P4B/$c"_"$c"_face_albedo.png" /tmp/p5/tex/$c"_face_albedo.png" /tmp/p5/hairv_$c.npz /tmp/p5/tex/$c"_brow_rgba.png"
  $B -b --python fix_p5.py -- $P3/$c/$c.glb /tmp/p5/glb/$c.glb $c /tmp/p5/rep_$c.json > /tmp/p5/fix_$c.log 2>&1 ) &
done; wait
grep -hE "EXPORTED|Traceback|Error" /tmp/p5/fix_*.log
bash install_p5.sh
if [ -n "$SHOTS" ]; then cd /workspace/slice-skinfix-check; for c in jules mara; do TAG=$TAG bash tools/skinfix/render_p3.sh $c /workspace/college-hacker-game/art-work/renders_skinfix_dec16_p5/iter "$SHOTS" > /dev/null & done; wait; fi
echo ITER_DONE
