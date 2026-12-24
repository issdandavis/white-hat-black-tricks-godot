"""v11p2 candidate A: smooth the PALM-side profile of each finger along its length (removes
palm-side pad bulges / scallops), optional lateral widening of the distal finger (Mara taper).
Only palm-facing vertices move, along the palm direction; dorsal side and nails untouched.
Usage: blender -b <v10h.blend> -P sculpt_p2a.py -- <out.blend>
Env: P2_SIG (smoothing sigma in t, 0.07), P2_AMT (0..1, 1), P2_WIDEN (lateral factor at distal, 1.0),
     P2_T0/P2_T1 influence range in t (-0.25..0.85), P2_THUMB (0/1)"""
import bpy, sys, os, math
import numpy as np
from collections import defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
OUT = sys.argv[sys.argv.index('--')+1]
def E(k,d):
    v=os.environ.get('P2_'+k); return d if v is None else type(d)(v)
SIG=E('SIG',0.07); AMT=E('AMT',1.0); WIDEN=E('WIDEN',1.0); T0=E('T0',-0.25); T1=E('T1',0.85); THUMB=E('THUMB',0)
print('P2A', dict(SIG=SIG,AMT=AMT,WIDEN=WIDEN,T0=T0,T1=T1,THUMB=THUMB))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks; basis=kb[0]
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])
Mb=np.array(body.matrix_world); Mi=np.linalg.inv(Mb)
hv=hand_vert_indices(me); groups=weld_groups(me,hv); W=bone_weights(body)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
displ=defaultdict(lambda: np.zeros(3))
for side in 'lr':
    HF=HandFrame(arm,side); sgn=1.0 if side=='l' else -1.0
    side_idx=[g[0] for g in groups if CO[g[0]][0]*sgn>0]
    for f in FINGERS:
        if f=='thumb' and not THUMB: continue
        ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
        fw={i: sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3)) for i in side_idx}
        members=[i for i in side_idx if fw[i]>0.5]
        tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in members)
        # extended chain backwards into palm for the finger base region
        d0=(ch[1]-ch[0])/seg[0]
        def loc(p):
            s,c,d,_=closest_on_polyline(p,ch)
            if s<=1e-9 and (p-ch[0]).dot(d0)<0:
                s=(p-ch[0]).dot(d0); c=ch[0]+d0*s; d=d0
            elif s>=total-1e-9:
                s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
            dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
            return s,c,d,dn,lat
        # palm-side envelope as function of t
        TT={}
        for i in side_idx:
            p=CO[i]; s,c,d,dn,lat=loc(p); r=p-c
            TT[i]=(s/tip_s, r.dot(lat), r.dot(dn), fw[i])
        tb=np.arange(T0-0.1, 1.0, 0.02)
        env=np.full(len(tb), np.nan)
        for bi,tc in enumerate(tb):
            vals=[-TT[i][2] for i in side_idx if abs(TT[i][0]-tc)<0.025 and TT[i][3]>0.35 and TT[i][2]<0 and abs(TT[i][1])<0.012]
            if len(vals)>=2: env[bi]=np.percentile(vals,90)
        ok=~np.isnan(env)
        if ok.sum()<5: continue
        env=np.interp(tb, tb[ok], env[ok])
        k=int(3*SIG/0.02); ker=np.exp(-0.5*(np.arange(-k,k+1)*0.02/SIG)**2); ker/=ker.sum()
        envs=np.convolve(np.pad(env,k,mode='edge'),ker,mode='valid')
        cnt=0
        for i in side_idx:
            t,u,v,w=TT[i]
            if w<0.25 or t<T0-0.1 or t>T1+0.1: continue
            if v>=0: continue   # palm side only (v = dorsal component)
            e=np.interp(t,tb,env); es=np.interp(t,tb,envs)
            # palm-facing weight: how palm-ward the vertex is relative to envelope
            pf=ss(0.15,0.6,(-v)/max(e,1e-5))
            infl=pf*ss(0.25,0.5,w)*ss(T0-0.1,T0,t)*(1-ss(T1,T1+0.1,t))
            if infl<=0: continue
            p=CO[i]; s,c,d,dn,lat=loc(p)
            # move along palm direction (-dn): delta envelope
            dv=(es-e)*AMT*infl*min(1.0, (-v)/max(e,1e-5))
            dlt=-dn*dv
            if WIDEN!=1.0 and f!='thumb':
                wf=1+(WIDEN-1)*ss(0.45,0.8,t)*(1-ss(0.9,0.97,t))
                dlt=dlt+lat*(u*(wf-1))*infl
            displ[i]+=dlt; cnt+=1
        print(' ',side,f,'palm verts moved',cnt,'env mm', np.round(env*1000,1).tolist())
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
for o in list(bpy.data.objects):
    if '_nail_' in o.name.lower(): bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.has_custom_normals:
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception as e: print('fail', e)
        o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
