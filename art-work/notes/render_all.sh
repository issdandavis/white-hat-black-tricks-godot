cd /workspace/college-hacker-game/art-work/src/char3d
B=/workspace/gamedev/bin/blender; F=../../characters/3d/jules_build.blend
$B -b $F --python s3_render.py -- expr 64 100 2>&1 | grep -i "WROTE\|error"
$B -b $F --python s3_render.py -- hero 96 100 2>&1 | grep -i "WROTE\|error"
$B -b $F --python s3_render.py -- turn 64 100 2>&1 | grep -i "WROTE\|error"
echo ALLDONE
