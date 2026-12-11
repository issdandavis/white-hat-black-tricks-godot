#!/bin/bash
cd /workspace/college-hacker-game/art-work/src/char3d
B=/workspace/gamedev/bin/blender; F=../../characters/3d/theo_build.blend
$B -b $F --python s3_render.py -- turn 96 100 2>&1 | grep -E "WROTE|Error"
$B -b $F --python s3_render.py -- expr 64 100 2>&1 | grep -E "WROTE|Error"
$B -b $F --python s3_render.py -- hero 128 100 2>&1 | grep -E "WROTE|Error"
python3 s6_sheets.py theo
echo RENDER_DONE
