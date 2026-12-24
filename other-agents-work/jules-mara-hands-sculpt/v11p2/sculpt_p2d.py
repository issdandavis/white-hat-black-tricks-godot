"""v11p2 candidate D: fill the palm-side/side joint GROOVES on the fingers by smoothing each
finger's radius field r(t, angle) along t, and pushing vertices outward only where the local
radius lies below that smoothed envelope (grooves fill; bulges untouched). Dorsal side kept.
Optional extra lateral widening on distal finger (P2D_WIDEN).
Usage: blender -b <blend> -P sculpt_p2d.py -- <out.blend>
Env: P2D_SIG (t sigma 0.06), P2D_AMT (1.0), P2D_ASIG (angular sigma deg 25), P2D_WIDEN (1.0)"""
import bpy, sys, os
import numpy as np
from collections import defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
OUT = sys.argv[sys.argv.index('--')+1]
SIG=float(os.environ.get('P2D_SIG','0.06')); AMT=float(os.environ.get('P2D_AMT','1.0'))
ASIG=float(os.environ.get('P2D_ASIG','25')); WIDEN=float(os.environ.get('P2D_WIDEN','1.0'))
AMIN=float(os.environ.get('P2D_AMIN','55'))
print('P2D', dict(SIG=SIG,AMT=AMT,ASIG=ASIG,WIDEN=WIDEN,AMIN=AMIN))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks; basis=kb[0]
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])
hv=hand_vert_indices(me); groups=weld_groups(me,hv); W=bone_weights(body)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
displ=defaultdict(lambda: np.zeros(3))
DT=0.01
for side in 'lr':
    HF=HandFrame(arm,side); sgn=1.0 if side=='l' else -1.0
    side_idx=[g[0] for g in groups if CO[g[0]][0]*sgn>0]
    for f in FINGERS:
        if f=='thumb': continue
        ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
        fw={i: sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3)) for i in side_idx}
        members=[i for i in side_idx if fw[i]>0.5]
        tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in members)
        d0=(ch[1]-ch[0])/seg[0]
        def loc(p):
            s,c,d,_=closest_on_polyline(p,ch)
            if s<=1e-9 and (p-ch[0]).dot(d0)<0:
                s=(p-ch[0]).dot(d0); c=ch[0]+d0*s; d=d0
            elif s>=total-1e-9:
                s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
            dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
            return s,c,d,dn,lat
        P={}
        for i in side_idx:
            if fw[i]<0.2: continue
            p=CO[i]; s,c,d,dn,lat=loc(p); r=p-c
            u=r.dot(lat); v=r.dot(dn)
            ang=np.degrees(np.arctan2(u,-v))  # 0 dorsal, +-180 palm
            P[i]=(s/tip_s, ang, np.hypot(u,v), fw[i], c, dn, lat, u, v)
        tb=np.arange(-0.1, 1.02, DT); ab=np.arange(-180, 181, 10.0)
        # radius field: max radius in bin (outer envelope), only verts well weighted
        F=np.full((len(tb),len(ab)), np.nan)
        for i,(t,a,rr,w,*_) in P.items():
            if w<0.4: continue
            ti=int(round((t-tb[0])/DT)); ai=int(round((a-ab[0])/10.0))
            for dj in (-1,0,1):
                for dk in (-1,0,1):
                    jj=ti+dj; kk=ai+dk
                    if 0<=jj<len(tb) and 0<=kk<len(ab):
                        F[jj,kk]=rr if np.isnan(F[jj,kk]) else max(F[jj,kk],rr)
        # fill missing along t by interpolation per angle
        for k in range(len(ab)):
            col=F[:,k]; ok=~np.isnan(col)
            if ok.sum()>=2: F[:,k]=np.interp(tb, tb[ok], col[ok])
        for j in range(len(tb)):
            row=F[j]; ok=~np.isnan(row)
            if ok.sum()>=2 and ok.sum()<len(ab): F[j]=np.interp(ab, ab[ok], row[ok])
        F=np.nan_to_num(F, nan=0.0)
        # smooth along angle
        ka=int(3*ASIG/10); kera=np.exp(-0.5*(np.arange(-ka,ka+1)*10/ASIG)**2); kera/=kera.sum()
        Fa=np.stack([np.convolve(np.pad(F[j],ka,mode='wrap'),kera,mode='valid') for j in range(len(tb))])
        # smooth along t
        kt=int(3*SIG/DT); kert=np.exp(-0.5*(np.arange(-kt,kt+1)*DT/SIG)**2); kert/=kert.sum()
        Fs=np.stack([np.convolve(np.pad(Fa[:,k],kt,mode='edge'),kert,mode='valid') for k in range(len(ab))],axis=1)
        def bil(G,t,a):
            x=(t-tb[0])/DT; y=(a-ab[0])/10.0
            x0=int(np.clip(np.floor(x),0,len(tb)-2)); y0=int(np.clip(np.floor(y),0,len(ab)-2))
            fx=np.clip(x-x0,0,1); fy=np.clip(y-y0,0,1)
            return (G[x0,y0]*(1-fx)*(1-fy)+G[x0+1,y0]*fx*(1-fy)+G[x0,y0+1]*(1-fx)*fy+G[x0+1,y0+1]*fx*fy)
        cnt=0; mx=0
        for i,(t,a,rr,w,c,dn,lat,u,v) in P.items():
            if t< -0.05 or t>0.95: continue
            aa=abs(a)
            pal=ss(AMIN-25, AMIN+15, aa)  # palm side and sides, fade toward dorsal
            infl=pal*ss(0.2,0.45,w)*ss(-0.05,0.05,t)*(1-ss(0.86,0.95,t))
            dlt=np.zeros(3)
            if infl>0 and rr>1e-6:
                target=bil(Fs,t,a); cur=bil(F,t,a)
                # groove depth relative to local envelope; fill toward smoothed envelope
                fill=max(0.0, target-cur)
                # scale by how far out the vertex is (outer surface moves fully)
                fill*=min(1.0, rr/max(cur,1e-6))
                if fill>0:
                    dirv=(lat*u + dn*v)/rr  # outward radial
                    dlt=dlt+dirv*fill*AMT*infl; cnt+=1; mx=max(mx,fill*AMT*infl)
            if WIDEN!=1.0:
                wf=1+(WIDEN-1)*ss(0.40,0.78,t)*(1-ss(0.93,1.0,t))
                dlt=dlt+lat*(u*(wf-1))*ss(0.25,0.5,w)
            if dlt.any(): displ[i]+=dlt
        print(' ',side,f,'filled',cnt,'max fill mm',round(mx*1000,2))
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
print('NAILS', len([o for o in bpy.data.objects if '_nail_' in o.name.lower()]))
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.has_custom_normals:
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception as e: print('fail', e)
        o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
