
import json, struct, sys
def load(p):
    b=open(p,'rb').read()
    ln=struct.unpack('<I',b[12:16])[0]
    return json.loads(b[20:20+ln])
for p in sys.argv[1:]:
    g=load(p)
    print("=====",p)
    print("asset",g.get("asset"), "extensionsUsed", g.get("extensionsUsed"), "extensionsRequired", g.get("extensionsRequired"))
    print("-- images")
    for i,im in enumerate(g.get("images",[])):
        print(i, im.get("name"), im.get("mimeType"), "bv", im.get("bufferView"))
    print("-- textures")
    for i,t in enumerate(g.get("textures",[])):
        print(i, t)
    print("-- materials")
    for m in g.get("materials",[]):
        pbr=m.get("pbrMetallicRoughness",{})
        keys={k:v for k,v in m.items() if k not in ("name","pbrMetallicRoughness")}
        print(m.get("name"), "base", pbr.get("baseColorTexture"), pbr.get("baseColorFactor"), "mr", pbr.get("metallicRoughnessTexture"), "rough", pbr.get("roughnessFactor"), "metal", pbr.get("metallicFactor"), keys)
    print("-- meshes")
    for me in g.get("meshes",[]):
        tot=0; prims=[]
        for pr in me["primitives"]:
            n = g["accessors"][pr["indices"]]["count"]//3 if "indices" in pr else g["accessors"][pr["attributes"]["POSITION"]]["count"]//3
            tot+=n
            prims.append((pr.get("material"), n, sorted(pr["attributes"].keys()), pr.get("mode",4), list(pr.get("targets",[{}])[0].keys()) if pr.get("targets") else None))
        print(me.get("name"), "tris", tot, prims)
    print("-- nodes hidden/extras")
    for n in g.get("nodes",[]):
        if n.get("extensions") or n.get("extras"):
            print(n.get("name"), n.get("extensions"), n.get("extras"))
