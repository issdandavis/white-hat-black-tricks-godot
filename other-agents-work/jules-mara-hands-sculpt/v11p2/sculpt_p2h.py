"""v11p2 candidate H: CORRECTED palm mask (p2e/f/g mask was inverted: arccos(-v/r) is ~180 on the dorsal side, nails verified at angle +-180).
Laplacian relaxation (Taubin optional) of the PALM-side finger surface. tangential+normal Laplacian relaxation of the PALM-side finger surface
(welded topology), to remove the dark band creases / blotches that radial groove filling (p2d) left.
Dorsal side, tips and nails untouched. Body mesh only.
Usage: blender -b <blend> -P sculpt_p2e.py -- <out.blend>
Env: P2E_IT (iterations 12), P2E_LAM (0.5), P2E_T0/P2E_T1 (-0.05/0.93), P2E_AMIN (50)"""
import bpy, sys, os
import numpy as np
from collections import defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
OUT = sys.argv[sys.argv.index('--')+1]
IT=int(os.environ.get('P2E_IT','12')); LAM=float(os.environ.get('P2E_LAM','0.5'))
T0=float(os.environ.get('P2E_T0','-0.05')); T1=float(os.environ.get('P2E_T1','0.93')); AMIN=float(os.environ.get('P2E_AMIN','50'))
print('P2E', dict(IT=IT,LAM=LAM,T0=T0,T1=T1,AMIN=AMIN))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks; basis=kb[0]
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])
hv=hand_vert_indices(me); groups=weld_groups(me,hv); W=bone_weights(body)
# welded index map
wid={}; 
for gi,g in enumerate(groups):
    for i in g: wid[i]=gi
NG=len(groups)
GP=np.array([CO[g[0]] for g in groups])
# adjacency on welded graph from edges
adj=defaultdict(set)
for e in me.edges:
    a,b=e.vertices
    if a in wid and b in wid and wid[a]!=wid[b]:
        adj[wid[a]].add(wid[b]); adj[wid[b]].add(wid[a])
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
wt=np.zeros(NG)
for side in 'lr':
    HF=HandFrame(arm,side); sgn=1.0 if side=='l' else -1.0
    side_g=[gi for gi,g in enumerate(groups) if CO[g[0]][0]*sgn>0]
    for f in FINGERS:
        if f=='thumb': continue
        ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
        d0=(ch[1]-ch[0])/seg[0]
        fw={gi: sum(W[groups[gi][0]].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3)) for gi in side_g}
        members=[gi for gi in side_g if fw[gi]>0.5]
        if not members: continue
        tip_s=max(total+(GP[gi]-ch[3]).dot(dl) for gi in members)
        for gi in side_g:
            if fw[gi]<0.2: continue
            p=GP[gi]; s,c,d,_=closest_on_polyline(p,ch)
            if s<=1e-9 and (p-ch[0]).dot(d0)<0: s=(p-ch[0]).dot(d0); c=ch[0]+d0*s; d=d0
            elif s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
            dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
            r=p-c; v=r.dot(dn); rr=np.linalg.norm(r - d*r.dot(d))
            ang=np.degrees(np.arccos(np.clip(v/max(rr,1e-9),-1,1)))  # 0 palm centre .. 180 dorsal centre
            t=s/tip_s
            if t<T0-0.05 or t>T1+0.05: continue
            w=ss(AMIN-20, AMIN+20, ang)*ss(0.2,0.45,fw[gi])*ss(T0-0.05,T0+0.05,t)*(1-ss(T1-0.06,T1+0.02,t))
            wt[gi]=max(wt[gi],w)
print('weighted groups', int((wt>0).sum()))
MU=float(os.environ.get('P2E_MU','0'))
P=GP.copy()
for it in range(IT):
  for L in ([LAM, MU] if MU!=0 else [LAM]):
    Q=P.copy()
    for gi in range(NG):
        if wt[gi]<=0 or not adj[gi]: continue
        nb=np.mean([P[j] for j in adj[gi]],axis=0)
        Q[gi]=P[gi]+L*wt[gi]*(nb-P[gi])
    P=Q
D=P-GP
print('MAXDISP mm', round(float(np.linalg.norm(D,axis=1).max())*1000,2), 'mean moved mm', round(float(np.linalg.norm(D,axis=1)[wt>0].mean())*1000,3))
DL=np.zeros_like(CO)
for gi,g in enumerate(groups):
    for i in g: DL[i]=D[gi]
for key in kb:
    for i in range(N):
        if DL[i].any(): key.data[i].co = np.array(key.data[i].co)+DL[i]
for i in range(N): me.vertices[i].co=basis.data[i].co
me.update()
print('NAILS', len([o for o in bpy.data.objects if '_nail_' in o.name.lower()]))
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.has_custom_normals:
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception as e: print('fail', e)
        o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
