#!/bin/bash
# waits until no other blender/godot render is running, then renders jobs one at a time
cd /workspace/jules-mara-hands-sculpt
while pgrep -f 'blender|godot' | grep -v $$ >/dev/null && [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
for t in t1 t8 t4; do v11p2/runall.sh phone jules jules_p2m2.blend cfg/phone_$t.json v11p2/r/p2m2_phone_jules_$t; done
v11p2/runall.sh type mara mara_p2m2.blend cfg/type_mara_q13.json v11p2/r/p2m2_type_mara_q13
v11p2/runall.sh type jules jules_p2m2.blend cfg/type_jules_q13.json v11p2/r/p2m2_type_jules_q13
echo QUEUE_DONE
