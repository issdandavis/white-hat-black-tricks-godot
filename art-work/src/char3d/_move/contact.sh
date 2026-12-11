#!/bin/bash
# usage: contact.sh <blend> <outdir> clip:view:nframes ...
B=$1; O=$2; shift 2
cd /workspace/college-hacker-game/art-work/characters/3d
for spec in "$@"; do
  IFS=: read c v n <<< "$spec"
  N=$(python3 -c "import json,sys" 2>/dev/null; echo)
  /workspace/gamedev/bin/blender -b $B --python-expr "import bpy;a=[x for x in bpy.data.actions if x.name.endswith('_$c')][0];open('/tmp/gs/_len','w').write(str(int(a.frame_range[1])))" >/dev/null 2>&1
  L=$(cat /tmp/gs/_len)
  F=$(python3 -c "n=$n;L=$L;print(','.join(str(max(1,round(1+i*(L-1)/(n-1)))) for i in range(n)))")
  /workspace/gamedev/bin/blender -b $B --python ../../src/char3d/s11_anim_preview.py -- $c $F $O/$c 6 30 $v 2>&1 | grep -iE "error" | head -2
  echo "$c $v $F"
done
