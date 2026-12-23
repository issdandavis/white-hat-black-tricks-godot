#!/bin/bash
# wait until no other blender/godot render is running, then run ours alone
cd /workspace/gra50_bend_wrinkles_growth/growth/real_skel/baby
while true; do
  n=$(ps -eo args | grep -E 'blender|godot' | grep -v grep | grep -v timeout | grep -v 'sh -c' | grep -v run_when_free | wc -l)
  [ "$n" -eq 0 ] && break
  sleep 10
done
echo "start $(date +%T)"
/workspace/gamedev/tools/blender/blender-5.3.0-linux-x64/blender -b --factory-startup -P render_baby.py -- "$@"
echo "end $(date +%T)"
