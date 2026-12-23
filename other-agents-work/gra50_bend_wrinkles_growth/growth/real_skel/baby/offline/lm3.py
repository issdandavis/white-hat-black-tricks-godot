import sys, os, json
import numpy as np
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open('baby_growth.py').read()
def P(st,keys,s='Left'):
    return np.vstack([v for n,v in st.items() if any(k in n.lower() for k in keys) and (s in n or s=='')])
for cb in json.loads(os.environ['COMBOS']):
  for a in [-0.5,0.0]:
    exec(SRC)
    for k,v in cb.items(): ANG[k]=v
    st0,s_,H=stage_np(N,a); morph_skull(st0,a)
    J=joint_points(st0)
    st={k:v.copy() for k,v in st0.items()}; pose_baby(st,a)
    # unposed joint positions: find posed by nearest? instead compute posed landmarks by bone geometry
    fem=P(st,['femur']); pel=P(st,['hip bone','sacrum']); tib=P(st,['tibia'])
    pc=pel.mean(0)
    # femur head = femur vertices nearest pelvis
    d=np.linalg.norm(fem-pc,axis=1); hip=fem[d<np.percentile(d,3)].mean(0)
    # knee = femur far end
    d2=np.linalg.norm(fem-hip,axis=1); knee=fem[d2>np.percentile(d2,97)].mean(0)
    d3=np.linalg.norm(tib-knee,axis=1); ank=tib[d3>np.percentile(d3,97)].mean(0)
    sk=P(st,['parietal','frontal','occipital'],'')
    hum=P(st,['humerus']); fore=np.vstack([P(st,['radius']),P(st,['ulna'])])
    hand=P(st,['metacarpal','capitate','hamate'])
    sh=hum[np.linalg.norm(hum-sk.mean(0),axis=1)<np.percentile(np.linalg.norm(hum-sk.mean(0),axis=1),3)].mean(0)
    d4=np.linalg.norm(hum-sh,axis=1); elb=hum[d4>np.percentile(d4,97)].mean(0)
    hc=hand.mean(0)
    f=lambda p:'(%+.3f,%+.3f)'%(p[1],p[2])
    print(cb,a,'skull',f(sk.mean(0)),'hip',f(hip),'knee',f(knee),'ankle',f(ank),'shoulder',f(sh),'elbow',f(elb),'hand',f(hc))
