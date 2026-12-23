import numpy as np, sys, time
sys.path.insert(0,'.')
from fastlayer import SkinLayer
step=int(sys.argv[1]) if len(sys.argv)>1 else 8
for who in ['jules','mara']:
  W=who.capitalize(); D=np.load(f'data/{who}_anim.npz')
  cloths={'jules':['Jules_Hoodie','Jules_Jeans'],'mara':['Mara_Top','Mara_Pants','Mara_Apron']}[who]
  tot=[0,0,0,0,0]
  for act in ['idle','walk','run','talk_explain','vault','jump','idle_relaxed']:
    frames=D['frames|'+act]
    for fi in range(0,len(frames),step):
        V=D[f'{W}_Body|'+act][fi].astype(float); T=D[f'{W}_Body|tris']
        L=SkinLayer(V,T,0.0002)
        for c in cloths:
            C=D[c+'|'+act][fi].astype(float)
            sr,CP,f,N,d=L.signed(C,'rim'); sw,*_=L.signed(C,'wind'); sp,*_=L.signed(C,'pseudo')
            near=d<0.04
            tot[0]+=int((near&(np.sign(sr)!=np.sign(sw))).sum()); tot[1]+=int((near&(np.sign(sp)!=np.sign(sw))).sum()); tot[2]+=int(near.sum())
            tot[3]+=int((near&(sr>0)&(sw<0)).sum()); tot[4]+=1
  print(who,'cloth-frames',tot[4],'rim-method disagree',tot[0],'pseudo disagree',tot[1],'near pts',tot[2],'rim-method false outside',tot[3],flush=True)
D=np.load('data/jules_anim.npz'); V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T,0.0002); C=D['Jules_Hoodie|idle'][54].astype(float)
for meth in ['pseudo','rim','wind']:
    t0=time.time()
    for _ in range(3): L.signed(C,meth)
    print(meth, round((time.time()-t0)/3,3),'s',flush=True)
