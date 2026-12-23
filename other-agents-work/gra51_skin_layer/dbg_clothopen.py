import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from collections import Counter
for who,cls in [('jules',['Jules_Hoodie','Jules_Jeans','Jules_Body']),('mara',['Mara_Top','Mara_Pants','Mara_Apron','Mara_Body'])]:
    D=np.load(f'data/{who}_anim.npz')
    for c in cls:
        inv,CW,TW=weld(D[c+'|idle'][0].astype(float),D[c+'|tris'])
        cnt=Counter()
        for t in TW:
            for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): cnt[(min(a,b),max(a,b))]+=1
        print(c,'welded',len(CW),'boundary edges',sum(v==1 for v in cnt.values()),'nonmanifold',sum(v>2 for v in cnt.values()))
