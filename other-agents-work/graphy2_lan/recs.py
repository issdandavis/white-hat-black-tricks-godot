import socket, json
s = socket.create_connection(("127.0.0.1", 8772), timeout=30)
f = s.makefile("rwb", buffering=0)
f.write(b'{"action":"lan_status","records":true}\n')
r=json.loads(f.readline())
recs=r["result"]["build"].get("records") or r.get("obs",{}).get("lan",{}).get("build",{}).get("records",[])
json.dump(recs, open("records.json","w"), indent=1)
for x in sorted(recs, key=lambda x:x["id"]):
    p=[round(v,2) for v in x["pos"]]
    print(x["id"], x["piece"], p, "rot", round(x["rot_y"]), x["by"], "fp", [round(v,1) for v in x["footprint"]], "h", x["height"])
