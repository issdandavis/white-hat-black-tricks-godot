# side coords: u = -y (screen right = +u). Report joints: head side = smaller u if head is left.
import sys, os, json, numpy as np
sys.argv=['x']
src=open('offline/solid_preview.py').read().split("if __name__")[0]
exec(src)
exec(open('baby_growth.py').read())
def P(st,keys,s='Left'):
    return np.vstack([v for n,v in st.items() if any(k in n.lower() for k in keys) and (s in n or s=='')])
def joints(st):
    fem=P(st,['femur']); pel=P(st,['hip bone','sacrum']); tib=P(st,['tibia'])
    pc=pel.mean(0)
    d=np.linalg.norm(fem-pc,axis=1); hip=fem[d<np.percentile(d,3)].mean(0)
    d2=np.linalg.norm(fem-hip,axis=1); knee=fem[d2>np.percentile(d2,97)].mean(0)
    d3=np.linalg.norm(tib-knee,axis=1); ank=tib[d3>np.percentile(d3,97)].mean(0)
    foot=P(st,['metatarsal','phalanx of foot','distal phalanx of the foot'])
    d4=np.linalg.norm(foot-ank,axis=1); toe=foot[d4>np.percentile(d4,90)].mean(0)
    return hip,knee,ank,toe,pc
combos=json.loads(os.environ.get('COMBOS','[{}]'))
age=float(os.environ.get('AGE','0.0'))
for cb in combos:
    exec(open('baby_growth.py').read())
    for k,v in cb.items(): ANG[k]=v
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    hip,knee,ank,toe,pc=joints(st)
    skull=P(st,['skull','cranium','frontal'],s='')
    U=lambda p: -p[1]
    head_left = U(skull.mean(0)) < U(pc)
    print(cb, 'head_left' if head_left else 'HEAD_RIGHT', 'H',round(H,3))
    for nm,p in [('hip',hip),('knee',knee),('ankle',ank),('toe',toe),('pelvis',pc),('skull',skull.mean(0))]:
        print('   %-6s u=%+.4f z=%+.4f'%(nm,U(p),p[2]))
    # signed toward head: positive means ankle is toward head from knee
    sgn = 1 if head_left else -1
    print('   ankle-vs-knee toward head: %+.4f ; ankle-to-pelvis dist %.4f ; knee-to-pelvis dist %.4f ; toe u %+.4f' % (sgn*(U(knee)-U(ank)), np.linalg.norm(ank-pc), np.linalg.norm(knee-pc), U(toe)))
