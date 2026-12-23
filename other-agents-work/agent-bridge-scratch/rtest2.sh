#!/bin/bash
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
cd /workspace/college-hacker-game/godot_slice
$B --path . --rendering-driver vulkan --resolution 640x360 --fixed-fps 60 -- --agent-bridge --port 18797 --quality=low > /workspace/agent-bridge-scratch/logs/rtest2_godot.log 2>&1 &
GP=$!
sleep 8
python3 - <<'PY'
import sys, json; sys.path.insert(0,"tools/agent_client")
from bridge_client import Bridge
b=Bridge(18797, connect_timeout=120)
out={}
try:
    b.call("reset", seed=1, start="day1")
    out["room"]=b.call("observe", views=["third"])["obs"]["views"]
    out["room_profile"]=b.call("profile", frames=120)["result"]
    for a in [("go_to",{"target":"beat:unpack_box:A"}),("interact",{"id":"beat:unpack_box:A"}),("choose",{"index":0}),("go_to",{"target":"beat:unpack_place"}),("interact",{"id":"beat:unpack_place"}),
              ("go_to",{"target":"beat:unpack_box:A"}),("interact",{"id":"beat:unpack_box:A"}),("choose",{"index":0}),("go_to",{"target":"beat:unpack_place"}),("interact",{"id":"beat:unpack_place"}),
              ("go_to",{"target":"beat:day1:phone"}),("interact",{"id":"beat:day1:phone"}),("go_to",{"target":"beat:day1:bus"})]:
        r=b.call(a[0], **a[1])
    r=b.call("observe", views=["first","second","third"]); out["street"]=r["obs"]["views"]
    out["street_profile"]=b.call("profile", frames=120)["result"]
    b.call("interact", id="beat:day1:bus")
    r=b.call("observe", views=["first","second","third"]); out["hill"]=r["obs"]["views"]
    out["hill_profile"]=b.call("profile", frames=120)["result"]
    b.call("quit")
except Exception as e: out["err"]=repr(e)
json.dump(out, open("/workspace/agent-bridge-scratch/logs/rtest2.json","w"), indent=1); print("RTEST2", list(out))
PY
wait $GP; echo "GODOT_EXIT $?"
