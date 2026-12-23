import socket, json, sys
port = int(sys.argv[1])
s = socket.create_connection(("127.0.0.1", port), timeout=20)
f = s.makefile("rwb", buffering=0)
n = 0
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    msg = json.loads(line)
    n += 1
    msg.setdefault("id", n)
    f.write((json.dumps(msg) + "\n").encode())
    while True:
        r = f.readline()
        if not r: print("EOF"); sys.exit(1)
        try: j = json.loads(r)
        except Exception: print("RAW", r); continue
        if j.get("id", n) == msg["id"] or "id" not in j:
            print(json.dumps(j)); break
        else:
            print("OTHER", json.dumps(j)[:300])
