import sys, json
sys.path.insert(0, "/workspace/shared-tools/lan_multiplayer")
from lan_multiplayer.client import BridgeClient
plan = json.load(open(sys.argv[1]))
log = []
with BridgeClient(8768, timeout=20) as c:
    c.hello()
    st = c.call("lan_status", records=True)["result"]["build"]["records"]
    print("before:", len(st), "pieces")
    for p in plan:
        req = dict(p); req["by"] = "new-bot-1"
        r = c.call("build_place", **req)
        res = r.get("result", {})
        rec = res.get("record", {})
        line = {"plan": p, "ok": r.get("ok"), "id": res.get("id"), "pos": rec.get("pos"), "rot_y": rec.get("rot_y"),
                "error": r.get("error")}
        print(json.dumps(line))
        log.append(line)
json.dump(log, open(sys.argv[1] + ".log.json", "w"), indent=1)
