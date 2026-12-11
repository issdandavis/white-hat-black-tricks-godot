import socket, json, sys, itertools
import os; PORT=int(os.environ.get("PORT","8769")); _id=itertools.count(1)
class C:
    def __init__(s):
        s.sock=socket.create_connection(("127.0.0.1",PORT),timeout=30); s.f=s.sock.makefile("rb")
    def call(s,action,**kw):
        i=next(_id); msg={"id":i,"action":action}; msg.update(kw)
        s.sock.sendall((json.dumps(msg)+"\n").encode())
        while True:
            line=s.f.readline()
            if not line: return {"error":"closed"}
            try: r=json.loads(line)
            except Exception: continue
            if r.get("id",i)==i: return r
if __name__=="__main__":
    c=C()
    for a in json.loads(sys.argv[2]):
        kw=a.get("args",{})
        print(a["action"], json.dumps(c.call(a["action"],**kw))[:6000])
