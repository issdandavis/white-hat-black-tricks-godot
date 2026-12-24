"""v11p2 tip rounding: fingertips keep full width until ~t0.86 but taper only in the last ~5% (blunt cap).
Rescale each distal cross-section toward a rounded (superellipse) dome profile starting at TS, and pull
squared corners of the distal cross-section toward an ellipse. Optionally lift nails outward.
Usage: blender -b <blend> -P sculpt_tip.py -- <out.blend>
Env: TIP_TS 0.86, TIP_Q 2.2, TIP_P 0.85 (profile = (1-x^Q)^P), TIP_STR 1.0, TIP_ELL 0.5 (corner rounding),
     TIP_NAIL 0.0 (nail lift mm along dorsal), TIP_THUMB 0 (apply to thumb)"""
import bpy, sys, os
import numpy as np
from collections import defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
OUT=sys.argv[sys.argv.index('--')+1]
E=lambda k,d: float(os.environ.get(k,d))
TS=E('TIP_TS',0.86); Q=E('TIP_Q',2.2); PP=E('TIP_P',0.85); STR=E('TIP_STR',1.0); ELL=E('TIP_ELL',0.5)
NAIL=E('TIP_NAIL',0.0); MINK=E('TIP_MINK',0.0); PINCH=E('TIP_PINCH',1.0); THUMB=E('TIP_THUMB',0)>0
print('TIP',dict(TS=TS,Q=Q,P=PP,STR=STR,ELL=ELL,NAIL=NAIL,THUMB=THUMB))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks; basis=kb[0]
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])
hv=hand_vert_indices(me); groups=weld_groups(me,hv); W=bone_weights(body)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
displ=defaultdict(lambda: np.zeros(3))
fings=['index','middle','ring','pinky']+(['thumb'] if THUMB else [])
for side in 'lr':
    HF=HandFrame(arm,side); sgn=1.0 if side=='l' else -1.0
    side_idx=[g[0] for g in groups if CO[g[0]][0]*sgn>0]
    for f in fings:
        ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
        fw={i: sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3)) for i in side_idx}
        members=[i for i in side_idx if fw[i]>0.5]
        def loc(p):
            s,c,d,_=closest_on_polyline(p,ch)
            if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
            return s,c,d
        tip_s=max(loc(CO[i])[0] for i in members)
        # reference half sizes near TS
        ref=[]
        for i in members:
            s,c,d=loc(CO[i]); t=s/tip_s
            if abs(t-(TS-0.01))<0.02:
                dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
                r=CO[i]-c; ref.append((abs(r.dot(lat)),abs(r.dot(dn))))
        ref=np.array(ref); a0=np.percentile(ref[:,0],97); b0=np.percentile(ref[:,1],97)
        cnt=0
        for i in side_idx:
            w=fw[i]
            if w<0.25: continue
            s,c,d=loc(CO[i]); t=s/tip_s
            if t<TS or t>1.02: continue
            dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
            r=CO[i]-c; u=r.dot(lat); v=r.dot(dn)
            x=np.clip((t-TS)/(1.0-TS),0,1)
            # PINCH<1: shorten the dome so it ends at a rounded cap instead of a point
            xx=min(1.0,x/PINCH) if PINCH<1 else x
            prof=max(1e-3,(1-xx**Q))**PP
            prof=max(prof,MINK)
            k=1-(1-prof)*STR
            # corner rounding: points far out on both axes pulled toward ellipse
            cu=abs(u)/a0; cv=abs(v)/b0
            corner=np.clip((min(cu,cv)-0.45)/0.35,0,1)
            rr=np.hypot(u/a0, v/b0)  # ellipse radius
            ke=1.0
            if rr>1e-6:
                # superellipse-ish: current point radius relative to ellipse; pull corners in by ELL*corner
                ke=1.0-ELL*corner*ss(TS,TS+0.05,t)*(1-ss(0.985,1.02,t))*0.25
            infl=ss(0.25,0.5,w)
            kk=1-(1-k*ke)*infl
            if kk>=0.9999: continue
            displ[i]+= lat*(u*(kk-1)) + dn*(v*(kk-1)); cnt+=1
        print(' ',side,f,'tip %.1f'%(tip_s*1000),'a0 %.1f b0 %.1f'%(a0*1000,b0*1000),'moved',cnt)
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
if NAIL>0:
    Mi=np.array(body.matrix_world)
    for o in bpy.data.objects:
        n=o.name.lower()
        if o.type!='MESH' or '_nail_' not in n: continue
        side=n[-1]; f=[x for x in fings+['thumb'] if x in n][0]
        HF=HandFrame(arm,side)
        # dorsal dir in world -> nail local
        dw=HF.dorsal_n/np.linalg.norm(HF.dorsal_n)
        Mw=np.array(o.matrix_world); dl_=np.linalg.inv(Mw[:3,:3])@dw
        for v in o.data.vertices: v.co = np.array(v.co)+dl_*NAIL/1000
        if o.data.shape_keys:
            for key in o.data.shape_keys.key_blocks:
                for v in key.data: v.co = np.array(v.co)+dl_*NAIL/1000
        print('  nail lifted', o.name)
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.has_custom_normals:
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception as e: print('fail', e)
        o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
