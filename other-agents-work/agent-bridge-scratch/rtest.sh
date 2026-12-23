#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
cd /workspace/college-hacker-game/godot_slice
$B --path . --rendering-driver vulkan --resolution 640x360 --fixed-fps 60 -- --agent-bridge --port 18796 --quality=low > /workspace/agent-bridge-scratch/logs/rtest_godot.log 2>&1 &
GP=$!
sleep 8
python3 - <<'PY'
import sys; sys.path.insert(0,"tools/agent_client")
from bridge_client import Bridge
b=Bridge(18796, connect_timeout=120)
try:
    r=b.call("reset", seed=1, start="day1"); print("reset", r["ok"])
    r=b.call("observe", views=["first","second","third"]); print(r["obs"].get("views"))
    b.call("quit")
except Exception as e: print("ERR", e)
PY
wait $GP; echo "GODOT_EXIT $?"
