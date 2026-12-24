#!/bin/bash
cd /workspace/jules-mara-hands-sculpt/v11p2
while [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
for q in q20 q20b; do for c in mara jules; do ./runpose.sh $c "$c"_p2m2.blend type_laptop_desk 0.5 cfg/type_"$c"_$q.json r/p2m2_type_"$c"_$q; done; done
./runphone_spread.sh jules jules_p2m2.blend cfg/phone_y1.json r/p2m2s_phone_jules_y1
echo QUEUE_DONE
