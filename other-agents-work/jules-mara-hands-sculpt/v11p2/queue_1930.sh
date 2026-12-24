#!/bin/bash
cd /workspace/jules-mara-hands-sculpt/v11p2
while kill -0 837962 2>/dev/null; do sleep 15; done
while [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
for t in t8 t1 t4; do ./runphone_spread.sh jules jules_p2m2.blend cfg/phone_$t.json r/p2m2s_phone_jules_$t; done
echo QUEUE_DONE
