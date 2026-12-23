import numpy as np
from angles import unit, ang, hand_frame, FINGERS, THUMB

def feats(world, handed, flip_z=False):
    P=np.array(world,float)
    if handed=='Left': P[:,0]*=-1
    R=hand_frame(P)
    if flip_z: R=R*np.array([-1,1,-1])
    Pl=P@R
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
        pp=prox-(prox@z)*z
        rel[name]=np.linalg.norm(pp)/max(np.linalg.norm(prox),1e-9)
        f[name+'_spread']=np.degrees(np.arctan2(unit(pp)@x, unit(pp)@y))
    c,m,i,t=[Pl[k] for k in THUMB]
    meta_t=m-c; prox_t=i-m; dist_t=t-i
    f['thumb_mcp_flex']=ang(meta_t,prox_t)
    f['thumb_ip_flex']=ang(prox_t,dist_t)
    mt=unit(meta_t)
    f['thumb_cmc_palmar']=np.degrees(np.arcsin(np.clip(mt@z,-1,1)))
    f['thumb_cmc_across']=np.degrees(np.arctan2(mt@x, mt@y))
    f['thumb_cmc_flex']=ang(meta_t, Pl[9]-Pl[0])
    return f, rel
