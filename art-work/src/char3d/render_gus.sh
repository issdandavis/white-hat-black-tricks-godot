#!/bin/bash
cd /workspace/college-hacker-game/art-work/src/char3d
B=/workspace/gamedev/bin/blender; F=../../characters/3d/gus_build.blend
$B -b $F --python s3_render.py -- turn 64 100 2>&1 | grep -E "WROTE|Error"
$B -b $F --python s3_render.py -- expr 48 100 2>&1 | grep -E "WROTE|Error"
$B -b $F --python s3_render.py -- hero 96 100 2>&1 | grep -E "WROTE|Error"
echo RENDER_DONE
