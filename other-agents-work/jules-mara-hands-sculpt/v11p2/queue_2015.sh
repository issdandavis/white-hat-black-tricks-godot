#!/bin/bash
cd /workspace/jules-mara-hands-sculpt
while [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
for t in v4 v5; do ./v11p2/runphone_spread.sh jules jules_p2m2.blend v11p2/cfg/phone_$t.json v11p2/r/p2m2s_phone_jules_$t; done
for c in mara jules; do ./v11p2/runpose.sh $c "$c"_p2m2.blend type_laptop_desk 0.5 cfg/type_"$c"_q15a.json r/p2m2_type_"$c"_q15a; done
echo QUEUE_DONE
