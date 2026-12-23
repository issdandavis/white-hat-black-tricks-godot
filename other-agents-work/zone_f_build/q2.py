import sys, json
sys.path.insert(0, "/workspace/shared-tools/lan_multiplayer")
from lan_multiplayer.client import BridgeClient
port = int(sys.argv[1])
reqs = json.loads(sys.argv[2])
out_all = []
with BridgeClient(port, timeout=20) as c:
    c.hello()
    for r in reqs:
        a = r.pop("action")
        out = c.call(a, **r)
        out_all.append({"req": a, "reply": out})
json.dump(out_all, open(sys.argv[3], "w"), indent=1)
