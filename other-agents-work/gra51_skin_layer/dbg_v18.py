import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastsolve import outward_dirs
from solve5 import ClosedField
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    SP=Samples(C,TC,3); P=SP.points(C)
    s,CP,fi,N,d=L.signed(P,method='rim')
    od=outward_dirs(P,s,CP,N,N)
    inv,CW,TW=weld(C,TC); F=ClosedField(CW,TW)
    sc,CPc,dc=F.signed(P)
    # cloth outward normal at closest cloth point: from inside solid to outside
    # use face normal of closest cloth face; determine orientation by signed
    print(c,'samples',len(P),'inside body',(s<0).sum(),'viol<1mm',(s<0.001).sum(),'deepest',-s.min()*1000)
    # winding orientation of cloth: face normals point ?
    from fastlayer import winding_batch
    # cast: for points inside cloth solid, direction to closest point ...
    # cloth outward dir for a point: 
    ins=s<0
    # nearest cloth face normal
    dd,cpt,cfi,_r=F.mesh.closest(P)
    fn=np.cross(CW[TW[cfi,1]]-CW[TW[cfi,0]],CW[TW[cfi,2]]-CW[TW[cfi,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
    # orient fn outward: test point cpt+eps*fn should be outside
    eps=2e-4
    w1=winding_batch(cpt+eps*fn,CW,TW); out_sign=np.where(np.abs(w1)>0.5,-1,1)
    cn=fn*out_sign[:,None]
    dot=np.einsum('ij,ij->i',od,cn)
    for lab,m in [('inside',ins),('inside deeper than 5mm',s<-0.005)]:
        print('  ',lab,m.sum(),'dot(body outward, cloth outward normal): <-0.5:',(dot[m]<-0.5).sum(),' -0.5..0.5:',((dot[m]>=-0.5)&(dot[m]<=0.5)).sum(),' >0.5:',(dot[m]>0.5).sum())
    # which body component is closest
    lab_b=L.lab[L.inv[T[fi,0]]]
    print('   closest body comp for inside samples',{int(k):int((lab_b[ins]==k).sum()) for k in np.unique(lab_b[ins])})
    # depth distribution
    print('   depth pct mm',np.round(np.percentile(-s[ins]*1000,[10,50,90,100]),2))
    # thickness: distance between walls
