#!/bin/bash
cd /workspace/jules-mara-hands-sculpt/v11p2
while pgrep -f queue_2325.sh >/dev/null; do sleep 15; done
while [ $(pgrep -c -f 'blender -b|godot') -gt 0 ]; do sleep 20; done
../v11p2/runphone_twist.sh jules jules_p2m2.blend cfg/phone_b1.json r/p2m2s_phone_jules_b1
echo QUEUE_DONE
