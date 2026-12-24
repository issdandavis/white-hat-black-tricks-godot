#!/bin/bash
cd /workspace/jules-mara-hands-sculpt/v11p2
while [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
for c in mara jules; do ./runpose_s.sh $c "$c"_p2m2.blend type_laptop_desk 0.5 cfg/type_"$c"_q22.json r/p2m2_type_"$c"_q22; done
echo QUEUE_DONE
