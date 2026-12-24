"""v11p2 candidate B: lateral widening of the distal finger (both sides of the finger, all around),
to fix Mara's palm-view taper. Optional per-finger factors. Keeps tip cap (t>0.97) unchanged scale.
Usage: blender -b <blend_with_or_without_nails> -P sculpt_p2b.py -- <out.blend>
Env: P2B_WIDEN (default factor at distal, 1.10), P2B_F (json dict finger->factor, optional),
     P2B_T0 (start of ramp, 0.40), P2B_T1 (full from, 0.78), P2B_TIP (fade start 0.93)"""
import bpy, sys, os, json
import numpy as np
from collections import defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
OUT = sys.argv[sys.argv.index('--')+1]
WIDEN=float(os.environ.get('P2B_WIDEN','1.10')); FF=json.loads(os.environ.get('P2B_F','{}'))
T0=float(os.environ.get('P2B_T0','0.40')); T1=float(os.environ.get('P2B_T1','0.78')); TIP=float(os.environ.get('P2B_TIP','0.93'))
print('P2B', dict(WIDEN=WIDEN,FF=FF,T0=T0,T1=T1,TIP=TIP))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks; basis=kb[0]
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])
hv=hand_vert_indices(me); groups=weld_groups(me,hv); W=bone_weights(body)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
displ=defaultdict(lambda: np.zeros(3))
for side in 'lr':
    HF=HandFrame(arm,side); sgn=1.0 if side=='l' else -1.0
    side_idx=[g[0] for g in groups if CO[g[0]][0]*sgn>0]
    for f in FINGERS:
        if f=='thumb': continue
        wf_=FF.get(f,WIDEN)
        if wf_==1.0: continue
        ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
        fw={i: sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3)) for i in side_idx}
        members=[i for i in side_idx if fw[i]>0.5]
        tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in members)
        d0=(ch[1]-ch[0])/seg[0]
        cnt=0
        for i in side_idx:
            w=fw[i]
            if w<0.25: continue
            p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
            if s<=1e-9 and (p-ch[0]).dot(d0)<0:
                s=(p-ch[0]).dot(d0); c=ch[0]+d0*s; d=d0
            elif s>=total-1e-9:
                s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
            t=s/tip_s
            if t<T0 or t>1.0: continue
            dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
            r=p-c; u=r.dot(lat)
            infl=ss(0.25,0.5,w)*ss(T0,T1,t)*(1-ss(TIP,1.0,t))
            if infl<=0: continue
            displ[i]+= lat*(u*(wf_-1))*infl; cnt+=1
        print(' ',side,f,'factor',wf_,'verts',cnt)
NEW=CO.copy(); maxd=0
for g in groups:
    ds=[displ[i] for i in g if i in displ]
    if not ds: continue
    dd=np.mean(ds,axis=0); maxd=max(maxd,float(np.linalg.norm(dd)))
    for i in g: NEW[i]=CO[i]+dd
print('MAXDISP mm', round(maxd*1000,2))
DL=NEW-CO
for key in kb:
    for i in range(N):
        if DL[i].any():
            key.data[i].co = np.array(key.data[i].co)+DL[i]
for i in range(N): me.vertices[i].co=basis.data[i].co
me.update()
nails=[o.name for o in bpy.data.objects if '_nail_' in o.name.lower()]
print('NAILS KEPT', len(nails), nails[:3])
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.has_custom_normals:
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception as e: print('fail', e)
        o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
