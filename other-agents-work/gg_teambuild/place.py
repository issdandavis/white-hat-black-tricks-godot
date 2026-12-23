import socket, json, sys
PORT=8771
s=socket.create_connection(("127.0.0.1",PORT),timeout=60); f=s.makefile("rwb")
def call(req):
    f.write((json.dumps(req)+"\n").encode()); f.flush()
    while True:
        line=f.readline()
        if line.strip(): return json.loads(line)
def records():
    return call({"action":"lan_status","records":True})["result"]["build"]["records"]
plan=json.load(open(sys.argv[1]))
log=[]
for item in plan:
    before={r["id"] for r in records()}
    req={"action":"build_place","piece":item["piece"],"cell":item["cell"],"rot":item.get("rot",0)}
    if "edge" in item: req["edge"]=item["edge"]
    resp=call(req)
    after=records()
    new=[r for r in after if r["id"] not in before]
    res=resp.get("result",resp.get("error"))
    print(json.dumps({"plan":item,"ok":resp.get("ok"),"result":res,"new_records":[{k:( [round(v,2) for v in r[k]] if k=="pos" else r[k]) for k in ("id","by","piece","pos","rot_y")} for r in new]}))
