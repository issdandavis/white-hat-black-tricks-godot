import socket, json, sys
s = socket.create_connection(("127.0.0.1", 8772), timeout=30)
f = s.makefile("rwb", buffering=0)
for line in open(sys.argv[1]):
    line=line.strip()
    if not line or line.startswith("#"): continue
    msg=json.loads(line)
    f.write((json.dumps(msg)+"\n").encode())
    r=json.loads(f.readline())
    res=r.get("result",{}); rec=res.get("record")
    if rec:
        print("OK ", rec["id"], rec["piece"], [round(v,2) for v in rec["pos"]], "rot", rec["rot_y"], rec["by"])
    else:
        r.pop("obs",None); print("RESP", json.dumps(r)[:600])
