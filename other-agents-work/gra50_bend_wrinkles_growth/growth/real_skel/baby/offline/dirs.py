import sys, os, json, math
import numpy as np
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open('baby_growth.py').read()
def P(st,keys,s='Left'):
    return np.vstack([v for n,v in st.items() if any(k in n.lower() for k in keys) and (s in n or s=='')])
def ang(v):  # angle in yz plane, degrees, 0 = +y (head end), 90 = up, 180/-180 = feet end, -90 = down
    return math.degrees(math.atan2(v[2], v[1]))
age=float(os.environ.get('AGE','-0.5'))
for cb in json.loads(os.environ['COMBOS']):
    exec(SRC)
    for k,v in cb.items(): ANG[k]=v
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    fem=P(st,['femur']); pel=P(st,['hip bone','sacrum']); tib=P(st,['tibia'])
    pc=pel.mean(0)
    d=np.linalg.norm(fem-pc,axis=1); hip=fem[d<np.percentile(d,3)].mean(0)
    d2=np.linalg.norm(fem-hip,axis=1); knee=fem[d2>np.percentile(d2,97)].mean(0)
    d3=np.linalg.norm(tib-knee,axis=1); ank=tib[d3>np.percentile(d3,97)].mean(0)
    foot=P(st,['metatarsal'])
    hum=P(st,['humerus']); fore=np.vstack([P(st,['radius']),P(st,['ulna'])])
    print(cb,'femur %.0f  tibia %.0f  humerus.. '%(ang(knee-hip),ang(ank-knee)), 'hip yz',np.round([hip[1],hip[2]],3),'knee',np.round([knee[1],knee[2]],3),'ankle',np.round([ank[1],ank[2]],3))
