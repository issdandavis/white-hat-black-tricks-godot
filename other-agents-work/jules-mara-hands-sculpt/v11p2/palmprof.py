import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
npz=sys.argv[sys.argv.index('--')+1]
n=np.load(npz)
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
MWb=np.array(body.matrix_world)
CO0=np.array([tuple(v.co) for v in me.vertices])@MWb[:3,:3].T+MWb[:3,3]
hv=set(hand_vert_indices(me)); W=bone_weights(body)
side='r'; HF=HandFrame(arm,side); pn=np.array(HF.palm_n); pn/=np.linalg.norm(pn)
print('FILE', npz)
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=np.array([i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3 and CO0[i][0]<0])
    S=[];RV=[];RL=[];C=[]
    for i in ids:
        p=CO0[i]; s,c,dd,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl)
        S.append(s); C.append(c); RV.append((p-c)); 
    S=np.array(S); RV=np.array(RV); C=np.array(C)
    # parameter by rest s
    # posed: local frame transported? approximate: use rest radial direction sign relative to palm
    pr=RV@pn
    lat=np.cross(dl,pn); lat/=np.linalg.norm(lat)
    lr=RV@lat
    P=n['posed']
    # posed radial: reconstruct posed centerline by averaging posed positions of slice verts near axis? use centroid of slice
    out={}
    for key,CO in (('rest',CO0),('posed',P)):
        pl=[];dl_=[];wl=[]
        for tc in np.arange(0.30,1.0,0.02):
            m=np.abs(S/total-tc)<0.012
            if m.sum()<6: pl.append(np.nan); continue
            cen=CO[ids[m]].mean(0)
            # direction: rest palm dir rotated? use rest radial vectors' palm component sign to pick palm verts
            pm=m & (pr>0.5*np.linalg.norm(RV,axis=1)) & (np.abs(lr)<0.35*np.linalg.norm(RV,axis=1))
            dm=m & (pr<-0.5*np.linalg.norm(RV,axis=1)) & (np.abs(lr)<0.35*np.linalg.norm(RV,axis=1))
            lm=m & (np.abs(lr)>0.6*np.linalg.norm(RV,axis=1))
            pl.append(np.linalg.norm(CO[ids[pm]]-cen,axis=1).mean()*1000 if pm.sum() else np.nan)
            dl_.append(np.linalg.norm(CO[ids[dm]]-cen,axis=1).mean()*1000 if dm.sum() else np.nan)
            wl.append(np.linalg.norm(CO[ids[lm]]-cen,axis=1).mean()*1000 if lm.sum() else np.nan)
        out[key]=(pl,dl_,wl)
        print(f, key, 'palm', ' '.join('%4.1f'%x for x in pl))
        print(f, key, 'dors', ' '.join('%4.1f'%x for x in dl_))
        print(f, key, 'side', ' '.join('%4.1f'%x for x in wl))
