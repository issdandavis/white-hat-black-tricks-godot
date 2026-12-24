#!/bin/bash
cd /workspace/jules-mara-hands-sculpt/v11p2
while ! grep -q QUEUE_DONE r/queue_2030.log; do sleep 20; done
while [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
for t in w1 w2; do ./runphone_spread.sh jules jules_p2m2.blend cfg/phone_$t.json r/p2m2s_phone_jules_$t; done
echo QUEUE_DONE
