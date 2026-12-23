import sys, json
sys.path.insert(0, "/workspace/shared-tools/lan_multiplayer")
from lan_multiplayer.client import BridgeClient
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8770
c = BridgeClient(port, timeout=30).connect()
c.hello()
r = c.call("lan_status", records=True)
res = r.get("result", r)
b = res.get("build", {})
print("ok", r.get("ok"), "pieces", b.get("pieces"))
for rec in b.get("records", []):
    print(json.dumps({k: rec.get(k) for k in ("id","piece","pos","rot_y","by","footprint","height")}))
st = c.call("build_status"); st.get("result",{}).pop("candidate",None)
print("status", json.dumps({k: st.get("result",{}).get(k) for k in ("active","grid_origin_y","pieces","lan_pieces")}))
c.close()
