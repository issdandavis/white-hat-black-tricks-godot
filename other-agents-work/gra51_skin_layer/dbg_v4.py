import numpy as np, sys, time
sys.path.insert(0,'/workspace/gra51_skin_layer')
from solve3 import solve3
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
who,act,fr,c=sys.argv[1:5]; fr=int(fr)
D=np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
fi=fr-1
V=D[f'{who.capitalize()}_Body|'+act][fi].astype(float); T=D[f'{who.capitalize()}_Body|tris']
L=SkinLayer(V,T); body=TriMesh(V,T)
C0=D[c+'|'+act][fi].astype(float); TC=D[c+'|tris']
t0=time.time()
C2,hist,res=solve3(L,C0,TC,gap=float(sys.argv[5]),body=body,verbose=True)
print('RESULT',res,'time',round(time.time()-t0,1),flush=True)
np.savez(f'/workspace/gra51_skin_layer/data/solved_v3dbg_{who}_{act}_{fr}_{c}.npz',C0=C0,C=C2,TC=TC)
