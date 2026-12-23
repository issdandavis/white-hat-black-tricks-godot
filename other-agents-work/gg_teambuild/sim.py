import json, math, sys
recs=[]
for line in open("recs.json"):
    if line.strip():
        d=json.loads(line); recs=d["result"]["build"]["records"]
FP={"wall":(3.6,0.2),"doorway":(3.6,0.2),"floor":(4,4),"ramp":(3.6,3.6),"roof":(4,4),"platform":(3.6,8),
    "crate":(1,1),"bench":(1.8,0.6),"sodium_streetlamp":(0.5,0.5)}
TOL=1e-4
def poly(pos,fp,rot):
    a=math.radians(rot); c=math.cos(a); s=math.sin(a); hw=fp[0]/2; hd=fp[1]/2
    pts=[(-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd)]
    return [(pos[0]+x*c+z*s, pos[2]-x*s+z*c) for x,z in pts]
def axes(p):
    out=[]
    for i in range(len(p)):
        x1,z1=p[i]; x2,z2=p[(i+1)%len(p)]
        e=(x2-x1,z2-z1); n=(-e[1],e[0]); l=math.hypot(*n); out.append((n[0]/l,n[1]/l))
    return out
def overlap2d(a,b):
    for ax in axes(a)+axes(b):
        pa=[x*ax[0]+z*ax[1] for x,z in a]; pb=[x*ax[0]+z*ax[1] for x,z in b]
        if min(max(pa),max(pb))-max(min(pa),min(pb))<=TOL: return False
    return True
def vov(y0,h0,y1,h1): return min(y0+h0,y1+h1)-max(y0,y1)>TOL
def check(piece,pos,rot,extra=()):
    hits=[]
    for r in list(recs)+list(extra):
        if not vov(pos[1],HEIGHT[piece],r["pos"][1],r["height"]): continue
        fp=r["footprint"]
        if overlap2d(poly(pos,FP[piece],rot),poly(r["pos"],(fp[0],fp[1]),r["rot_y"])):
            hits.append(r["id"]+" "+r["piece"])
    return hits
HEIGHT={"wall":3.8,"doorway":3.8,"floor":0.2,"ramp":3.8,"roof":1.8,"platform":1.25,"crate":1,"bench":0.85,"sodium_streetlamp":6}
if __name__=="__main__":
    print(len(recs),"records")
    from collections import Counter
    print(Counter(r["by"] for r in recs))
