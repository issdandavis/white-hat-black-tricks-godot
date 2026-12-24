import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
MWb=np.array(body.matrix_world)
CO=np.array([tuple(v.co) for v in me.vertices])@MWb[:3,:3].T+MWb[:3,3]
hv=set(hand_vert_indices(me)); W=bone_weights(body)
side=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'r'
HF=HandFrame(arm,side); pn=np.array(HF.palm_n); pn/=np.linalg.norm(pn)
print('FILE', bpy.data.filepath.split('/')[-1])
for f in ['index','middle','ring','pinky']:
    ch=[np.array(x) for x in HF.chains[f]]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    sx = -1 if side=='r' else 1
    ids=np.array([i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3 and np.sign(CO[i][0]- (arm.matrix_world.translation[0]))==sx])
    S=[];RV=[]
    for i in ids:
        p=CO[i]; s,c,dd,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl)
        S.append(s/total); RV.append(p-c)
    S=np.array(S); RV=np.array(RV)
    # local frame per vertex: use global finger dir approx
    d=(ch[3]-ch[0]); d/=np.linalg.norm(d)
    pv=pn-d*pn.dot(d); pv/=np.linalg.norm(pv)
    lat=np.cross(d,pv); lat/=np.linalg.norm(lat)
    v=RV@pv; u=RV@lat
    ang=np.degrees(np.arctan2(u,v))  # 0 palm
    rad=np.hypot(u,v)*1000
    nb=24
    ts=np.linspace(0.05,1.02,66)
    print(f, 'joints at t', round(seg[0]/total,2), round((seg[0]+seg[1])/total,2), 'n', len(ids))
    grid=[]
    for tc in ts:
        row=[]
        for b in range(nb):
            a0=-180+b*360/nb; a1=a0+360/nb
            m=(np.abs(S-tc)<0.010)&(ang>=a0)&(ang<a1)
            row.append(rad[m].mean() if m.sum() else np.nan)
        grid.append(row)
    grid=np.array(grid)
    # print palm sector mean (ang -45..45), dorsal, sides
    def sec(lo,hi):
        cols=[b for b in range(nb) if lo<= -180+b*360/nb+180/nb < hi]
        return np.nanmean(grid[:,cols],axis=1)
    for nm,(lo,hi) in {'palm':(-40,40),'dors':(140,180),'dors2':(-180,-140),'sideA':(50,130),'sideB':(-130,-50)}.items():
        x=sec(lo,hi)
        print('  %-5s'%nm, ' '.join('  . ' if np.isnan(q) else '%4.1f'%q for q in x))
    print('  t    ', ' '.join('%4.2f'%q for q in ts))
