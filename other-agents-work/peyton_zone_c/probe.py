import sys, json
sys.path.insert(0, "/workspace/shared-tools/lan_multiplayer")
from lan_multiplayer.client import BridgeClient
c = BridgeClient(8770, timeout=30).connect()
print("HELLO", json.dumps(c.hello()))
for a, kw in [("build_mode", {"on": True}), ("build_list_pieces", {}), ("lan_status", {"records": True})]:
    r = c.call(a, **kw)
    print("=== ", a)
    print(json.dumps(r, indent=1))
c.close()
