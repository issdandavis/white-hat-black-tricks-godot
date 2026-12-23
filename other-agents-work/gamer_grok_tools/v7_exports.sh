#!/bin/bash
T=/workspace/gamer_grok_tools
cd /workspace/college-hacker-game/godot_slice
echo "web export $(date +%T)"
timeout 1800 /workspace/gamedev/bin/godot --headless --path . --export-release "Web" ../web-export/index.html > $T/export_web.log 2>&1; echo "web exit $?"
echo "windows export $(date +%T)"
timeout 1800 /workspace/gamedev/bin/godot --headless --path . --export-release "Windows" ../windows-export/WhiteHatBlackTricks.exe > $T/export_win.log 2>&1; echo "win exit $?"
ls -la ../web-export ../windows-export
echo "EXPORTS_DONE $(date +%T)"
