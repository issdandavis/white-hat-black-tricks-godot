import sys, json
sys.path.insert(0, "/workspace/shared-tools/lan_multiplayer")
from lan_multiplayer.client import BridgeClient
port = int(sys.argv[1])
reqs = json.loads(sys.argv[2])
with BridgeClient(port, timeout=20) as c:
    h = c.hello()
    for r in reqs:
        a = r.pop("action")
        out = c.call(a, **r)
        print(json.dumps({"req": a, "reply": out})[:6000])
