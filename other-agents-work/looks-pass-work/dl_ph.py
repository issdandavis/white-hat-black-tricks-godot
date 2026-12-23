import json, os, urllib.request, sys, concurrent.futures as cf
OUT="/workspace/college-hacker-game/art-work/materials/harbor_end"
IDS="rough_linen wool_boucle denim_fabric_03 worn_corrugated_iron".split()
meta=json.load(open("ph_tex.json"))
MAPS={"Diffuse":"diff","nor_gl":"nor_gl","Rough":"rough","AO":"ao"}
def get(u,dst):
    req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req,timeout=120) as r: open(dst,"wb").write(r.read())
def one(i):
    try:
        f=json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{i}",headers={"User-Agent":"Mozilla/5.0"}),timeout=60))
        d=f"{OUT}/{i}"; os.makedirs(d,exist_ok=True)
        got=[]
        for k,s in MAPS.items():
            if k in f and "1k" in f[k]:
                u=f[k]["1k"]["jpg"]["url"]; get(u,f"{d}/{i}_{s}_1k.jpg"); got.append(s)
        info=meta[i]
        json.dump({"id":i,"name":info["name"],"authors":list(info["authors"].keys()),"url":f"https://polyhaven.com/a/{i}","license":"CC0","maps_1k":got,"dimensions_cm":info.get("dimensions")},open(f"{d}/{i}.json","w"),indent=1)
        return i,got
    except Exception as e:
        return i,str(e)
with cf.ThreadPoolExecutor(2) as ex:
    for r in ex.map(one,IDS): print(*r)
