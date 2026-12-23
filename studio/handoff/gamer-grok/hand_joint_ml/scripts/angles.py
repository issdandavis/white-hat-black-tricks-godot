import json, numpy as np, collections
FINGERS={'index':[5,6,7,8],'middle':[9,10,11,12],'ring':[13,14,15,16],'pinky':[17,18,19,20]}
THUMB=[1,2,3,4]
FEAT=[]  # names filled below

def unit(v):
    n=np.linalg.norm(v,axis=-1,keepdims=True); return v/np.maximum(n,1e-9)

def ang(a,b):
    c=np.clip((unit(a)*unit(b)).sum(-1),-1,1); return np.degrees(np.arccos(c))

def hand_frame(P):
    # P: 21x3. palm axes
    wrist=P[0]; idx=P[5]; mid=P[9]; pky=P[17]
    y=unit(mid-wrist)                      # along palm toward fingers
    x=idx-pky; x=unit(x-(x@y)*y)           # across palm, toward index (radial)
    z=np.cross(x,y)                        # palm normal
    # orient z to point out of the back? define z so that palm side is -z: use thumb CMC side
    if (P[2]-wrist)@z < 0: z=-z            # thumb side is palm side -> make z palmar
    x=np.cross(y,z)
    return np.stack([x,y,z],1)             # columns

def features(world, mirror_left, handed):
    P=np.array(world,float)
    if handed=='Left': P[:,0]*=-1          # mirror left hands to right-hand convention
    R=hand_frame(P); Pl=P@R                 # local coords
    x,y,z=np.eye(3)
    f={}
    for name,ids in FINGERS.items():
        m,p,d,t=[Pl[i] for i in ids]
        b0=m-Pl[0] if name!='index' else m-Pl[0]
        # metacarpal direction: wrist->mcp
        meta=unit(m-Pl[0]); prox=p-m; inter=d-p; dist=t-d
        # MCP flexion: signed angle of prox vs metacarpal in plane spanned by metacarpal and palmar z
        def signed_flex(ref, v):
            ref=unit(ref); n=unit(np.cross(ref,z))  # axis
            v2=v-(v@n)*n
            return np.degrees(np.arctan2(unit(v2)@z, unit(v2)@ref))
        f[name+'_mcp_flex']=signed_flex(meta,prox)
        f[name+'_pip_flex']=signed_flex(prox,inter)
        f[name+'_dip_flex']=signed_flex(inter,dist)
        # spread: angle of prox projected on palm plane vs y, positive toward index side (x)
        pp=prox-(prox@z)*z
        f[name+'_spread']=np.degrees(np.arctan2(unit(pp)@x, unit(pp)@y))
    # thumb: joints CMC (1), MCP(2), IP(3), tip(4)
    c,m,i,t=[Pl[k] for k in THUMB]
    meta_t=m-c; prox_t=i-m; dist_t=t-i
    f['thumb_mcp_flex']=ang(meta_t,prox_t)
    f['thumb_ip_flex']=ang(prox_t,dist_t)
    # thumb opposition: direction of metacarpal relative to palm: flexion toward palm (z) and across (x)
    mt=unit(meta_t)
    f['thumb_cmc_palmar']=np.degrees(np.arcsin(np.clip(mt@z,-1,1)))
    f['thumb_cmc_across']=np.degrees(np.arctan2(mt@x, mt@y))
    f['thumb_cmc_flex']=ang(meta_t, Pl[9]-Pl[0])
    return f

NAMES=[f'{fg}_{j}' for fg in FINGERS for j in ['mcp_flex','pip_flex','dip_flex','spread']]+['thumb_mcp_flex','thumb_ip_flex','thumb_cmc_palmar','thumb_cmc_across','thumb_cmc_flex']

def bone_ok(world):
    P=np.array(world,float)
    palm=np.linalg.norm(P[9]-P[0])
    if palm<1e-4: return False
    segs=[]
    for ids in list(FINGERS.values())+[THUMB]:
        for a,b in zip(ids[:-1],ids[1:]): segs.append(np.linalg.norm(P[b]-P[a])/palm)
    segs=np.array(segs)
    return bool(segs.min()>0.12 and segs.max()<1.1)
