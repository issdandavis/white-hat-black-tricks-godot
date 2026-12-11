import json,sys
from agent import C
c=C()
plan=json.load(open(sys.argv[1]))
log=[]
for p in plan:
    label=p.pop("label","")
    r=c.call("build_place",**p)
    res=r.get("result",{}) or {}
    rec=res.get("record",{})
    if r.get("ok"):
        q=rec["pos"]
        ok_zone = 8<=q[0]<=28 and 0<=q[2]<=20
        line=f'OK   {label:28s} {rec["id"]} {rec["piece"]} pos=({q[0]:.2f},{q[1]:.2f},{q[2]:.2f}) rot={rec.get("rot_y")} in_zone={ok_zone}'
    else:
        line=f'FAIL {label:28s} {p} -> {json.dumps(r.get("error"))}'
    print(line); log.append(line)
open("place_log.txt","a").write("\n".join(log)+"\n")
