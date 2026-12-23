#!/bin/bash
cd /workspace/college-hacker-game
cp -a web-export web-export-prev-2026-12-10-pre-touch
/workspace/gamer_grok_tools/touch_stills.sh
cd godot_slice
echo "web export $(date +%T)"
timeout 2400 /workspace/gamedev/bin/godot --headless --path . --export-release "Web" ../web-export/index.html > /workspace/gamer_grok_tools/touch_export_web.log 2>&1; echo "web exit $?"
ls -la ../web-export
echo "TOUCH_EXPORT_DONE $(date +%T)"
