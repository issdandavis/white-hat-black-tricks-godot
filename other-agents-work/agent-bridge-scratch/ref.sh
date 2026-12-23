#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
$B --path /workspace/college-hacker-game/godot_slice --rendering-driver vulkan --resolution 1280x720 --script /workspace/college-hacker-game/tools_inbox/three_views_ref/three_views.gd -- /workspace/agent-bridge-scratch/three_views_out > /workspace/agent-bridge-scratch/logs/ref_godot.log 2>&1
echo "REF_EXIT $?"
