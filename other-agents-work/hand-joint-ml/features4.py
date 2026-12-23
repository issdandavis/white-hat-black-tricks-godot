import numpy as np
from angles import unit, ang, hand_frame, FINGERS, THUMB
from features3 import feats as feats3

def dip_in_finger_plane(prox, inter, dist):
    n=np.cross(prox, inter)
    if np.linalg.norm(n)<1e-6*np.linalg.norm(prox)*np.linalg.norm(inter)+1e-12:
        return None
    n=unit(n)
    i2=unit(inter-(inter@n)*n); d2=dist-(dist@n)*n
    if np.linalg.norm(d2)<1e-9: return 0.0
    d2=unit(d2)
    return np.degrees(np.arctan2(np.cross(i2,d2)@n, i2@d2))

def feats(world, handed):
    f,rel=feats3(world, handed)
    P=np.array(world,float)
    if handed=='Left': P[:,0]*=-1
    for name,ids in FINGERS.items():
        m,p,d,t=[P[i] for i in ids]
        v=dip_in_finger_plane(p-m, d-p, t-d)
        f[name+'_dip_plane']=np.nan if v is None else v
        # unsigned
        f[name+'_dip_unsigned']=ang(t-d, d-p)
        f[name+'_pip_unsigned']=ang(d-p, p-m)
    return f, rel
