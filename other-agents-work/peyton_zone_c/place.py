import sys, json
sys.path.insert(0, "/workspace/shared-tools/lan_multiplayer")
from lan_multiplayer.client import BridgeClient
c = BridgeClient(8770, timeout=30).connect()
c.hello()
m = c.call("build_mode", on=True); print("mode", m.get("ok"), m.get("result"))
pieces = json.loads(sys.argv[1])
log = []
for p in pieces:
    r = c.call("build_place", **p)
    res = r.get("result", {})
    rec = res.get("record", {})
    out = {"req": p, "ok": r.get("ok"), "id": res.get("id"), "pos": rec.get("pos"), "rot_y": rec.get("rot_y"), "err": r.get("error")}
    print(json.dumps(out))
c.close()
