import sys, os
import json
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open('baby_growth.py').read()
def P(st,k,s='Left'):
    return np.vstack([v for n,v in st.items() if k in n.lower() and s in n])
for h in [int(x) for x in os.environ.get('HS','-120,-60,0,60,120,180').split(',')]:
  for k in [int(x) for x in os.environ.get('KS','0,140').split(',')]:
    exec(SRC)
    ANG['hip_flex']=h; ANG['knee']=k
    for kk,vv in json.loads(os.environ.get('EXTRA','{}')).items(): ANG[kk]=vv
    st,s_,H=stage_np(N,-0.5); morph_skull(st,-0.5); pose_baby(st,-0.5)
    fem=P(st,'femur'); tib=P(st,'tibia'); pel=P(st,'hip bone')
    # proximal femur end = closest to pelvis centroid
    pc=pel.mean(0)
    c=fem.mean(0); X=fem-c; _,_,vt=np.linalg.svd(X,full_matrices=False); t=X@vt[0]
    e1=fem[t<np.percentile(t,5)].mean(0); e2=fem[t>np.percentile(t,95)].mean(0)
    prox,dist=(e1,e2) if np.linalg.norm(e1-pc)<np.linalg.norm(e2-pc) else (e2,e1)
    d=dist-prox
    # tibia ends
    c=tib.mean(0); X=tib-c; _,_,vt=np.linalg.svd(X,full_matrices=False); t=X@vt[0]
    f1=tib[t<np.percentile(t,5)].mean(0); f2=tib[t>np.percentile(t,95)].mean(0)
    kp,an=(f1,f2) if np.linalg.norm(f1-dist)<np.linalg.norm(f2-dist) else (f2,f1)
    dt=an-kp
    print('hip %4d knee %3d  femur dir yz %s  tibia dir yz %s  knee yz %s hip yz %s'%(h,k,np.round(d[1:]/np.linalg.norm(d),2),np.round(dt[1:]/np.linalg.norm(dt),2),np.round(dist[1:],3),np.round(prox[1:],3)))
