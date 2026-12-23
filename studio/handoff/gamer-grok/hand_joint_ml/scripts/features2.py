import json, numpy as np, collections
from angles import unit, ang, hand_frame, FINGERS, THUMB

def feats(world, handed):
    P=np.array(world,float)
    if handed=='Left': P[:,0]*=-1
    R=hand_frame(P); Pl=P@R
    x,y,z=np.eye(3)
    f={}; rel={}
    def signed_flex(ref, v):
        ref=unit(ref); n=unit(np.cross(ref,z))
        v2=v-(v@n)*n
        return np.degrees(np.arctan2(unit(v2)@z, unit(v2)@ref))
    for name,ids in FINGERS.items():
        m,p,d,t=[Pl[i] for i in ids]
        meta=unit(m-Pl[0]); prox=p-m; inter=d-p; dist=t-d
        f[name+'_mcp_flex']=signed_flex(meta,prox)
        f[name+'_pip_flex']=signed_flex(prox,inter)
        f[name+'_dip_flex']=signed_flex(inter,dist)
        chord=t-m; pc=chord-(chord@z)*z
        L=np.linalg.norm(chord)
        rel[name]=np.linalg.norm(pc)/max(L,1e-9)
        f[name+'_spread']=np.degrees(np.arctan2(unit(pc)@x, unit(pc)@y))
    c,m,i,t=[Pl[k] for k in THUMB]
    meta_t=m-c; prox_t=i-m; dist_t=t-i
    f['thumb_mcp_flex']=ang(meta_t,prox_t)
    f['thumb_ip_flex']=ang(prox_t,dist_t)
    mt=unit(meta_t)
    f['thumb_cmc_palmar']=np.degrees(np.arcsin(np.clip(mt@z,-1,1)))
    f['thumb_cmc_across']=np.degrees(np.arctan2(mt@x, mt@y))
    f['thumb_cmc_flex']=ang(meta_t, Pl[9]-Pl[0])
    return f, rel

def bone_ratio_min(world):
    P=np.array(world,float); palm=np.linalg.norm(P[9]-P[0])
    segs=[]
    for ids in list(FINGERS.values())+[THUMB]:
        for a,b in zip(ids[:-1],ids[1:]): segs.append(np.linalg.norm(P[b]-P[a])/palm)
    return min(segs)
