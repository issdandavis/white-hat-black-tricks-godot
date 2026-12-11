import json
from agent import C
c=C()
r=c.call("lan_status",records=True)
b=r["result"]["build"]
print("pieces",b["pieces"])
for rec in b.get("records",[]):
    p=rec["pos"]
    zoneE = 28<=p[0]<=40 and 20<=p[2]<=32
    zoneT = 8<=p[0]<=28 and 0<=p[2]<=20
    print(f'{rec["id"]} {rec["piece"]:18s} x={p[0]:6.2f} y={p[1]:5.2f} z={p[2]:6.2f} rot={rec.get("rot_y",0):5.0f} by={rec.get("by")} {"ZONE_E" if zoneE else ""}{"TARGET" if zoneT else ""}')
