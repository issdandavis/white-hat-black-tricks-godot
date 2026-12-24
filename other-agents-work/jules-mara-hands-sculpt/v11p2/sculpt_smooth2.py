"""v11p2 tip relax: fingertips carry folded sharp edges (dihedral 90-180 deg) around t 0.93-0.96, which read as a
squared rim / thimble ring. Laplacian relaxation (optionally Taubin) of the distal finger, fading in from T0,
full from T1; both hands, welded groups. Nails kept (optionally lifted outward).
Usage: blender -b <blend> -P sculpt_tiprelax.py -- <out.blend>
Env: TR_IT 10, TR_LAM 0.5, TR_MU 0 (Taubin inflate, e.g. -0.53), TR_T0 0.80, TR_T1 0.90, TR_NAIL 0, TR_THUMB 0"""
import bpy, sys, os
import numpy as np
from collections import defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
OUT=sys.argv[sys.argv.index('--')+1]
E=lambda k,d: float(os.environ.get(k,d))
IT=int(E('TR_IT',10)); LAM=E('TR_LAM',0.5); MU=E('TR_MU',0.0); T0=E('TR_T0',0.80); T1=E('TR_T1',0.90); T2=E('TR_T2',9); T3=E('TR_T3',9)
NAIL=E('TR_NAIL',0.0); THUMB=E('TR_THUMB',0)>0
MODE=os.environ.get('TR_MODE','iso')
PROJ=('taubin' if MODE=='long' else MODE)
print('TR',dict(IT=IT,LAM=LAM,MU=MU,T0=T0,T1=T1,NAIL=NAIL))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks; basis=kb[0]
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])
hv=hand_vert_indices(me); groups=weld_groups(me,hv); W=bone_weights(body)
gid={}
for gi,g in enumerate(groups):
    for i in g: gid[i]=gi
# adjacency on welded groups
adj=defaultdict(set)
for p in me.polygons:
    vs=[gid.get(v, ('v',v)) for v in p.vertices]
    for a in range(len(vs)):
        x,y=vs[a],vs[(a+1)%len(vs)]
        if x!=y: adj[x].add(y); adj[y].add(x)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
fings=['index','middle','ring','pinky']+(['thumb'] if THUMB else [])
wt=defaultdict(float)
for side in 'lr':
    HF=HandFrame(arm,side); sgn=1.0 if side=='l' else -1.0
    side_idx=[g[0] for g in groups if CO[g[0]][0]*sgn>0]
    for f in fings:
        ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
        fw={i: sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3)) for i in side_idx}
        members=[i for i in side_idx if fw[i]>0.5]
        def S(p):
            s,c,d,_=closest_on_polyline(p,ch)
            if s>=total-1e-9: s=total+(p-ch[3]).dot(dl)
            return s
        tip=max(S(CO[i]) for i in members)
        for i in side_idx:
            w=fw[i]
            if w<0.25: continue
            t=S(CO[i])/tip
            if t<T0: continue
            ww=ss(0.25,0.5,w)*ss(T0,T1,t)*(1-ss(T2,T3,t))
            wt[gid[i]]=max(wt[gid[i]],ww)
# positions per group
P={g: CO[groups[g][0]].copy() for g in range(len(groups))}
P0={g:P[g].copy() for g in P}
idx=sorted(wt)
print('groups in region', len(idx))
TT={}
def step(f):
    new={}
    for g in idx:
        nb=[n for n in adj[g] if n in P]
        if not nb: continue
        if MODE in ('long','longiso'):
            # neighbours whose offset is mostly along the local tangent (finger axis): use difference of centroid of 'before' and 'after' along axis
            pass
        lap=np.mean([P[n] for n in nb],axis=0)-P[g]
        new[g]=P[g]+f*wt[g]*lap
    P.update(new)
for it in range(IT):
    step(LAM)
    if MU!=0: step(MU)
maxd=0; NEW=CO.copy()
for g in idx:
    d=P[g]-P0[g]; maxd=max(maxd,float(np.linalg.norm(d)))
    for i in groups[g]: NEW[i]=CO[i]+d
print('MAXDISP mm', round(maxd*1000,2))
DL=NEW-CO
for key in kb:
    for i in range(N):
        if DL[i].any(): key.data[i].co = np.array(key.data[i].co)+DL[i]
for i in range(N): me.vertices[i].co=basis.data[i].co
me.update()
if NAIL>0:
    for o in bpy.data.objects:
        n=o.name.lower()
        if o.type!='MESH' or '_nail_' not in n: continue
        HF=HandFrame(arm,n[-1]); dw=HF.dorsal_n/np.linalg.norm(HF.dorsal_n)
        dl_=np.linalg.inv(np.array(o.matrix_world)[:3,:3])@dw
        for v in o.data.vertices: v.co=np.array(v.co)+dl_*NAIL/1000
        if o.data.shape_keys:
            for key in o.data.shape_keys.key_blocks:
                for v in key.data: v.co=np.array(v.co)+dl_*NAIL/1000
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
