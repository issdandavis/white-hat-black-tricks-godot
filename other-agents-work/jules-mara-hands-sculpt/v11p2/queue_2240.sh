#!/bin/bash
cd /workspace/jules-mara-hands-sculpt/v11p2
while [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
for q in q21; do for c in mara jules; do ./runpose.sh $c "$c"_p2m2.blend type_laptop_desk 0.5 cfg/type_"$c"_$q.json r/p2m2_type_"$c"_$q; done; done
echo QUEUE_DONE
