import json,sys
from agent import C
c=C()
acts=json.loads(sys.argv[1])
for a in acts:
    r=c.call(a["action"],**a.get("args",{}))
    o=r.get("obs",{}) if isinstance(r,dict) else {}
    top={k:v for k,v in r.items() if k!="obs"}
    print("==",a["action"], json.dumps(top)[:5000])
    for k in o:
        if "build" in k: print("  obs."+k, json.dumps(o[k])[:8000])
    if "lan" in o: print("  obs.lan.build", json.dumps(o["lan"].get("build"))[:8000]); print("  lan peers:",o["lan"].get("peer_count"),"state",o["lan"].get("state"))
