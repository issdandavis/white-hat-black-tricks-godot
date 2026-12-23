import os, sys, math, numpy as np
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
def axis(V):
    c=V.mean(0); X=V-c; _,_,vt=np.linalg.svd(X,full_matrices=False); return vt[0]
for knee in (0,60,100,150):
  ANG.update(dict(spine_total=90, neck=95, head_nod=30, hip_flex=150, knee=knee, hip_abd=25))
  st,s_,H=stage_np(N,-0.5); pose_baby(st,-0.5)
  P=parts(st)
  fem=cat(st,P[('femur','L')]); tib=cat(st,P[('shank','L')])
  af=axis(fem); at=axis(tib)
  print(knee, 'femur axis yz', np.round(af[1:],2), 'tibia axis yz', np.round(at[1:],2), 'angle', round(math.degrees(math.acos(abs(np.clip(af@at,-1,1)))),1))
