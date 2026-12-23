import socket, struct, json, sys
def send(c, d):
    b = json.dumps(d).encode(); c.sendall(struct.pack("<I", len(b)) + b)
def recv(c):
    n = struct.unpack("<I", c.recv(4))[0]; buf=b""
    while len(buf) < n: buf += c.recv(n-len(buf))
    return json.loads(buf)
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", int(sys.argv[1]))); s.listen(1); s.settimeout(120)
c,_ = s.accept()
send(c, {"type":"handshake","major_version":"0","minor_version":"7"})
send(c, {"type":"env_info"}); print("env_info", recv(c))
send(c, {"type":"reset"}); print("reset", recv(c))
for i in range(5):
    send(c, {"type":"action","action":[{"move":[0.5]}]}); r = recv(c); print("step", i, r["obs"], r["reward"], r["done"])
send(c, {"type":"close"}); print("RL_FAKE_SERVER_OK")
