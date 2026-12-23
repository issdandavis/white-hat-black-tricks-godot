import socket, json, sys
port = 8772
s = socket.create_connection(("127.0.0.1", port), timeout=30)
f = s.makefile("rwb", buffering=0)
for line in sys.stdin:
    line=line.strip()
    if not line: continue
    msg=json.loads(line)
    f.write((json.dumps(msg)+"\n").encode())
    r=json.loads(f.readline())
    o=r.pop("obs",None)
    print(json.dumps(r)[:3000])
    if msg.get("action")=="lan_status" and o:
        print("LANBUILD", json.dumps(o.get("lan",{}).get("build"))[:6000])
        print("JULES", o.get("jules",{}).get("pos"))
