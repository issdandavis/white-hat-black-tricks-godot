import socket, json, sys
def call(port, obj, timeout=30):
    s = socket.create_connection(("127.0.0.1", port), timeout=timeout)
    f = s.makefile("r")
    s.sendall((json.dumps(obj)+"\n").encode())
    line = f.readline()
    s.close()
    return json.loads(line)
if __name__ == "__main__":
    port = int(sys.argv[1])
    print(json.dumps(call(port, json.loads(sys.argv[2])), indent=1))
