#!/bin/bash
cd /workspace/jules-mara-hands-sculpt/v11p2
while ! grep -q QUEUE_DONE r/queue_2020.log; do sleep 20; done
while [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
for c in mara jules; do ./runpose.sh $c "$c"_p2m2.blend type_laptop_desk 0.5 cfg/type_"$c"_q16c.json r/p2m2_type_"$c"_q16c; done
echo QUEUE_DONE
