import sys, json, math
sys.path.insert(0, "/workspace/shared-tools/lan_multiplayer")
from lan_multiplayer.client import BridgeClient
c = BridgeClient(8770, timeout=30).connect()
c.hello()
recs = c.call("lan_status", records=True)["result"]["build"]["records"]
c.close()
def ext(rec):
    x,y,z = rec["pos"]; fx,fz = rec["footprint"]
    r = round(rec["rot_y"]) % 180
    if r == 90: fx,fz = fz,fx
    return x-fx/2, x+fx/2, z-fz/2, z+fz/2, y, y+rec["height"]
print("total", len(recs))
for cx in (10,14,18,22,26):
    row=[]
    for cz in (2,6,10,14,18):
        hit=[]
        for rec in recs:
            x0,x1,z0,z1,y0,y1 = ext(rec)
            if x0 < cx+2-0.01 and x1 > cx-2+0.01 and z0 < cz+2-0.01 and z1 > cz-2+0.01:
                hit.append(f'{rec["piece"]}@{y0:.1f}-{y1:.1f}/{rec["by"].split(":")[1]}')
        row.append(f"({cx},{cz}): " + (", ".join(hit) if hit else "EMPTY"))
    print("\n".join(row)); print()
