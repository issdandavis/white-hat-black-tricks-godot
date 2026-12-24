#!/bin/bash
cd /workspace/jules-mara-hands-sculpt/v11p2
while [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
for c in mara jules; do ./runpose.sh $c "$c"_p2m2.blend type_laptop_desk 0.5 cfg/type_"$c"_q18.json r/p2m2_type_"$c"_q18; done
for c in mara jules; do ./runpose.sh $c "$c"_p2m2.blend type_laptop_desk 0.5 cfg/type_"$c"_q18b.json r/p2m2_type_"$c"_q18b; done
cd /workspace/jules-mara-hands-sculpt/v11p2
for t in x1 x2; do ./runphone_spread.sh jules jules_p2m2.blend cfg/phone_$t.json r/p2m2s_phone_jules_$t; done
echo QUEUE_DONE
