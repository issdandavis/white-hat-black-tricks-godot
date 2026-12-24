"""Finishing pass on v9k (no nails): fuller fingers, rounded dome fingertips, fuller palm pads.
Usage: blender -b <v9k.blend> -P finish_v9.py -- <out.blend>
Env: F_wide (lateral scale, default 1.10), F_thick (dorsal-palmar scale, default 1.06),
     F_tip0 (dome start t, 0.87), F_tipend (dome end radius fraction, 0.30), F_tippow (2.0),
     F_thenar, F_hypo, F_midpad (extra palm pad heights in m)
Writes the shape-key Basis, copies Basis into mesh vertices, clears custom split normals."""
import bpy, sys, os, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
from collections import defaultdict
OUT = sys.argv[sys.argv.index('--')+1]
def E(k, d): return float(os.environ.get('F_'+k, d))
WIDE=E('wide',1.10); THICK=E('thick',1.06)
TIP0=E('tip0',0.87); TIPEND=E('tipend',0.30); TIPPOW=E('tippow',2.0)
THENAR=E('thenar',0.0022); HYPO=E('hypo',0.0018); MIDPAD=E('midpad',0.0008)
print('FINISH PARAMS', dict(wide=WIDE,thick=THICK,tip0=TIP0,tipend=TIPEND,tippow=TIPPOW,thenar=THENAR,hypo=HYPO,midpad=MIDPAD))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
basis=me.shape_keys.key_blocks[0]
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])
NRM=np.array([tuple(v.normal) for v in me.vertices])
hv=hand_vert_indices(me)
groups=weld_groups(me,hv)
gidx={}
for gi,g in enumerate(groups):
    for i in g: gidx[i]=gi
W=bone_weights(body)
def fw_of(i, side):
    w=W[i]
    return {f: sum(w.get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3)) for f in FINGERS}
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def gauss(x,m,s): return math.exp(-0.5*((x-m)/s)**2)

displ=defaultdict(lambda: np.zeros(3))
for side in 'lr':
    HF=HandFrame(arm,side)
    sgn=1.0 if side=='l' else -1.0
    side_groups=[g for g in groups if CO[g[0]][0]*sgn>0]
    side_idx=[g[0] for g in side_groups]
    for f in FINGERS:
        ch=HF.chains[f]
        seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
        dl=(ch[3]-ch[2])/seg[2]
        fw={i: fw_of(i,side) for i in side_idx}
        members=[i for i in side_idx if fw[i][f]>0.5]
        tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in members)
        base_dn=HF.dorsal_n
        if f=='thumb':
            TP=CO[members]; X=TP-TP.mean(0)
            ev,evec=np.linalg.eigh(np.cov(X.T)); tn=evec[:,0]
            if tn.dot(HF.dorsal_n)<0: tn=-tn
            base_dn=tn
        def axis_at(s):
            if s>=total: return ch[3]+dl*(s-total), dl
            acc=0
            for q in range(3):
                if s<=acc+seg[q] or q==2:
                    d=(ch[q+1]-ch[q])/seg[q]; return ch[q]+d*(s-acc), d
                acc+=seg[q]
        # section centres
        nb=50; tb=(np.arange(nb)+0.5)/nb
        bins=defaultdict(list); vc={}
        for i in members:
            p=CO[i]
            s,c,d,_=closest_on_polyline(p,ch)
            if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
            dn=base_dn-d*base_dn.dot(d); dn/=np.linalg.norm(dn)
            lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
            r=p-c
            vc[i]=(s/tip_s, r.dot(lat), r.dot(dn), c, lat, dn)
            bins[int(np.clip(s/tip_s,0,0.9999)*nb)].append(i)
        C=np.full((nb,2),np.nan)
        for b in range(nb):
            ids=bins.get(b,[])
            if len(ids)<4: continue
            u=np.array([vc[i][1] for i in ids]); v=np.array([vc[i][2] for i in ids])
            C[b]=[(np.percentile(u,3)+np.percentile(u,97))/2,(np.percentile(v,3)+np.percentile(v,97))/2]
        for k in range(2):
            ok=~np.isnan(C[:,k]); C[:,k]=np.interp(tb,tb[ok],C[ok,k])
        sig=0.06*nb
        ker=np.exp(-0.5*(np.arange(-int(3*sig),int(3*sig)+1)/sig)**2); ker/=ker.sum()
        C=np.stack([np.convolve(np.pad(C[:,k],(len(ker)//2,),mode='edge'),ker,mode='valid') for k in range(2)],1)
        t0=0.45 if f=='thumb' else 0.15
        # fullness profile along finger: ramp in from base, full mid-finger, fade into dome zone
        def full_prof(t):
            return ss(t0-0.05, t0+0.15, t)
        # dome: measure radius of section at TIP0 (per direction) -> use per-vertex relative scaling
        # reference half extents at TIP0
        def half_ext(t):
            m=[i for i in members if abs(vc[i][0]-t)<0.02]
            if len(m)<4: return None
            cu=np.interp(t,tb,C[:,0]); cv=np.interp(t,tb,C[:,1])
            u=np.array([vc[i][1] for i in m])-cu; v=np.array([vc[i][2] for i in m])-cv
            return np.percentile(np.abs(u),95), np.percentile(np.abs(v),95)
        ref=half_ext(TIP0)
        for i in side_idx:
            wfi=fw[i][f]
            if wfi<0.25: continue
            p=CO[i]
            s,c,d,_=closest_on_polyline(p,ch)
            if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
            t=s/tip_s
            if t<t0-0.08 or t>1.02: continue
            dn=base_dn-d*base_dn.dot(d); dn/=np.linalg.norm(dn)
            lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
            r=p-c
            cu=np.interp(t,tb,C[:,0]); cv=np.interp(t,tb,C[:,1])
            u=r.dot(lat)-cu; v=r.dot(dn)-cv
            infl=ss(0.25,0.6,wfi)*ss(t0-0.08,t0+0.02,t)
            fp=full_prof(t)
            su=1+(WIDE-1)*fp; sv=1+(THICK-1)*fp
            if t>TIP0 and ref is not None:
                q=np.clip((t-TIP0)/(1.0-TIP0),0,1)
                dome=(max(0.0,1.0-q**TIPPOW))**(1.0/TIPPOW)
                # target scale relative to section at TIP0; blend from current
                tgt=TIPEND+(1-TIPEND)*dome
                # current relative size (approx via reference extents)
                ru=abs(u)/max(ref[0],1e-5); rv=abs(v)/max(ref[1],1e-5)
                # desired: keep shape but scale so that section follows dome; compute scale from extents
                cur=half_ext(t)
                if cur is not None:
                    ku=tgt*ref[0]*su/max(cur[0],1e-5); kv=tgt*ref[1]*sv/max(cur[1],1e-5)
                    bl=ss(TIP0,TIP0+0.03,t)
                    su=su*(1-bl)+ku*bl; sv=sv*(1-bl)+kv*bl
            dlt=lat*(u*(su-1))+dn*(v*(sv-1))
            displ[i]+=dlt*infl
    # palm pads (additive)
    wrist=HF.h(f'hand_{side}')
    kn=np.mean([HF.h(f'{f}_01_{side}') for f in ['index','middle','ring','pinky']],axis=0)
    palm_len=np.linalg.norm(kn-wrist); fwd=(kn-wrist)/palm_len
    acr=HF.across-fwd*HF.across.dot(fwd); acr/=np.linalg.norm(acr)
    for g in side_groups:
        i=g[0]; p=CO[i]; w=W[i]; n=NRM[i]
        fwv=fw_of(i,side)
        if w.get(f'hand_{side}',0.0)<0.35 or sum(fwv.values())>0.6: continue
        rel=p-wrist; a=rel.dot(fwd)/palm_len
        b=(rel-fwd*rel.dot(fwd)).dot(acr)
        pf=ss(-0.1,0.6,-n.dot(HF.dorsal_n))
        pw=ss(0.35,0.6,w.get(f'hand_{side}',0.0))
        dd=np.zeros(3)
        dd+=HF.palm_n*(THENAR*gauss(a,0.40,0.26)*ss(-0.006,0.020,b)*pf*pw)
        dd+=HF.palm_n*(HYPO*gauss(a,0.45,0.28)*ss(0.004,0.020,-b)*pf*pw)
        dd+=HF.palm_n*(MIDPAD*gauss(a,0.75,0.18)*gauss(b,0.0,0.03)*pf*pw)
        displ[i]+=dd

NEW=CO.copy(); maxd=0
for g in groups:
    ds=[displ[i] for i in g if i in displ]
    if not ds: continue
    dd=np.mean(ds,axis=0)
    maxd=max(maxd,float(np.linalg.norm(dd)))
    for i in g: NEW[i]=CO[i]+dd
print('MAXDISP mm', round(maxd*1000,2))
for i in range(N):
    basis.data[i].co=NEW[i]
    me.vertices[i].co=NEW[i]
me.update()
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.has_custom_normals:
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        try: bpy.ops.mesh.customdata_custom_splitnormals_clear(); print('cleared', o.name)
        except Exception as e: print('fail', o.name, e)
        o.select_set(False)
print('nails present:', [o.name for o in bpy.data.objects if '_nail_' in o.name.lower()])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
