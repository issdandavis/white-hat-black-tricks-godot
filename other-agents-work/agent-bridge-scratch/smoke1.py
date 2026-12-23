import sys, json, time
sys.path.insert(0, "/workspace/college-hacker-game/godot_slice/tools/agent_client")
from bridge_client import Bridge, launch
p = launch(port=18761, fast=True, log="/workspace/agent-bridge-scratch/logs/smoke1.jsonl", stdout_path="/workspace/agent-bridge-scratch/logs/smoke1_godot.log")
b = Bridge(18761)
t=time.time()
print(json.dumps(b.call("hello"))[:300])
r=b.call("reset", seed=1, start="day1"); print("reset", r["ok"], r.get("error"), round(time.time()-t,1))
o=r["obs"]; print(json.dumps({k:o[k] for k in ["clock","area","place","objective","focus","jules"]})[:1500])
print([ (n["id"],n["distance"]) for n in o["nearby"]][:12])
print(b.raw("garbage"))
print(b.call("fly")["error"])
for a in [dict(action="go_to",target="objective"), dict(action="interact", id="objective")]:
    pass
r=b.call("go_to", target="objective"); print("go_to", r["ok"], r.get("result"), r.get("error"), r["obs"]["focus"])
r=b.call("interact", id=r["obs"]["objective"]["target_id"]); print("interact", r["ok"], r.get("result"), r.get("error"), r["obs"]["menu"])
b.call("quit"); p.wait(30); print("total", round(time.time()-t,1))
