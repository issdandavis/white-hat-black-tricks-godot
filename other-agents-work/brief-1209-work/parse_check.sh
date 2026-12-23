#!/bin/bash
# quick parse check: load main.tscn headless for a few frames
cd /workspace/college-hacker-game/godot_slice
timeout 200 /workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . --quit-after 30 res://scenes/main.tscn > /workspace/brief-1209-work/parse_check.log 2>&1
grep -E "SCRIPT ERROR|Parse Error|Failed to load" /workspace/brief-1209-work/parse_check.log | head -10; echo PARSE_DONE
