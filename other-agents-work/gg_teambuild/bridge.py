import socket, json, sys
port=int(sys.argv[1]); reqs=[json.loads(a) for a in sys.argv[2:]]
s=socket.create_connection(("127.0.0.1",port),timeout=60); f=s.makefile("rwb")
for r in reqs:
    f.write((json.dumps(r)+"\n").encode()); f.flush()
    line=f.readline()
    print(line.decode())
