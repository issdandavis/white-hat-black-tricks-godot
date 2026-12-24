"""v10 pass on the v9 sculpt: keep fingertip width (raise taper), rounded domed tip ends,
subtle DIP/PIP joint definition on the dorsal side, without bead lumps.
Usage: blender -b <v9.blend> -P sculpt_v10.py -- <out_nonails.blend>
Env V10_*: see PARAMS. Removes old nail objects; regenerate with nails_v9.py afterwards.
Writes shape-key Basis, copies Basis to mesh, clears custom split normals."""
import bpy, sys, os, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
from collections import defaultdict
OUT = sys.argv[sys.argv.index('--')+1]
def E(k, d):
    v = os.environ.get('V10_'+k)
    return d if v is None else type(d)(v)
P = dict(
    wu=E('wu', 1.20),       # lateral scale at distal plateau
    wv=E('wv', 1.10),       # dorsal-palmar scale at distal plateau
    r0=E('r0', 0.42),       # ramp start t
    r1=E('r1', 0.80),       # ramp end t (plateau from here)
    td=E('td', 0.905),      # dome start t
    dome_p=E('dome_p', 2.4),# superellipse exponent (higher = squarer-round, keeps width longer)
    dome_end=E('dome_end', 0.22),  # radius fraction at the very tip
    tip_ext=E('tip_ext', 0.0),
    dome_h=E('dome_h', 0.0),   # tip dome height as fraction of tip half-thickness
    dome_q=E('dome_q', 2.0),   # dome profile exponent over radial fraction
    ts=E('ts', 0.945),      # tip cap smoothing start t
    ts_it=E('ts_it', 0),    # tip cap smoothing iterations
    ts_lam=E('ts_lam', 0.5),
    ts_mu=E('ts_mu', -0.53),     # extend tip along axis (fraction of finger length)
    dip=E('dip', 0.00045),  # dorsal DIP rise (m)
    pip=E('pip', 0.00035),  # dorsal PIP rise (m)
    dip_w=E('dip_w', 0.00025), # sideways DIP rise (m) per side
    thumb=E('thumb', 0.5),
    hold=E('hold', 0),          # 1 = v10e target-width mode
    tref=E('tref', 0.66),      # reference station for target width
    ku_hold=E('ku_hold', 0.95),# target lateral half-width at td, as fraction of ref
    kv_hold=E('kv_hold', 0.97),# target thickness half at td, as fraction of ref
    rnd_p=E('rnd_p', 2.0),     # rounding exponent past td (2 = ellipse)
    wmax=E('wmax', 1.6),       # max widen factor
  # fraction of the finger widening applied to thumb
)
print('V10 PARAMS', P)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
basis=me.shape_keys.key_blocks[0]
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])
hv=hand_vert_indices(me)
groups=weld_groups(me,hv)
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
        pip_t=(seg[0])/tip_s; dip_t=(seg[0]+seg[1])/tip_s
        def loc(p):
            s,c,d,_=closest_on_polyline(p,ch)
            if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
            dn=base_dn-d*base_dn.dot(d); dn/=np.linalg.norm(dn)
            lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
            return s, c, d, dn, lat
        # section centres
        nb=60; tb=(np.arange(nb)+0.5)/nb
        bins=defaultdict(list); TT={}
        for i in members:
            s,c,d,dn,lat=loc(CO[i]); r=CO[i]-c
            TT[i]=(s/tip_s, r.dot(lat), r.dot(dn))
            bins[int(np.clip(s/tip_s,0,0.9999)*nb)].append(i)
        C=np.full((nb,2),np.nan)
        for b in range(nb):
            ids=bins.get(b,[])
            if len(ids)<4: continue
            u=np.array([TT[i][1] for i in ids]); v=np.array([TT[i][2] for i in ids])
            C[b]=[(np.percentile(u,3)+np.percentile(u,97))/2,(np.percentile(v,3)+np.percentile(v,97))/2]
        for k in range(2):
            ok=~np.isnan(C[:,k]); C[:,k]=np.interp(tb,tb[ok],C[ok,k])
        sig=0.05*nb
        ker=np.exp(-0.5*(np.arange(-int(3*sig),int(3*sig)+1)/sig)**2); ker/=ker.sum()
        C=np.stack([np.convolve(np.pad(C[:,k],(len(ker)//2,),mode='edge'),ker,mode='valid') for k in range(2)],1)
        # half extents (95th pct) per bin
        HU=np.full(nb,np.nan); HV=np.full(nb,np.nan)
        for b in range(nb):
            ids=bins.get(b,[])
            if len(ids)<4: continue
            HU[b]=np.percentile(np.abs(np.array([TT[i][1] for i in ids])-C[b,0]),95)
            HV[b]=np.percentile(np.abs(np.array([TT[i][2] for i in ids])-C[b,1]),95)
        for arr in (HU,HV):
            ok=~np.isnan(arr); arr[:]=np.interp(tb,tb[ok],arr[ok])
        kk=np.ones(3)/3
        HU=np.convolve(np.pad(HU,1,mode='edge'),kk,mode='valid'); HV=np.convolve(np.pad(HV,1,mode='edge'),kk,mode='valid')
        isth = f=='thumb'
        fwu = 1+(P['wu']-1)*(P['thumb'] if isth else 1)
        fwv = 1+(P['wv']-1)*(P['thumb'] if isth else 1)
        td=P['td']
        hu_td=np.interp(td,tb,HU); hv_td=np.interp(td,tb,HV)
        def plateau(t): return ss(P['r0'], P['r1'], t)
        def dome(t):
            q=np.clip((t-td)/(1.0-td),0,1); p=P['dome_p']
            return P['dome_end']+(1-P['dome_end'])*max(0.0,1-q**p)**(1.0/p)
        t0=0.45 if isth else 0.15
        hu_ref=float(np.interp(P['tref'],tb,HU)); hv_ref=float(np.interp(P['tref'],tb,HV))
        if isth:
            hu_ref=float(np.interp(0.60,tb,HU)); hv_ref=float(np.interp(0.60,tb,HV))
        kuh=P['ku_hold'] if not isth else 1-(1-P['ku_hold'])*0.8
        kvh=P['kv_hold'] if not isth else 1-(1-P['kv_hold'])*0.8
        tref=P['tref'] if not isth else 0.60
        for i in side_idx:
            wfi=fw[i][f]
            if wfi<0.25: continue
            p0=CO[i]
            s,c,d,dn,lat=loc(p0)
            t=s/tip_s
            if t<t0-0.1 or t>1.05: continue
            r=p0-c
            cu=np.interp(min(t,0.999),tb,C[:,0]); cv=np.interp(min(t,0.999),tb,C[:,1])
            u=r.dot(lat)-cu; v=r.dot(dn)-cv
            infl=ss(0.25,0.6,wfi)*ss(t0-0.1,t0,t)
            pl=plateau(t)
            su=1+(fwu-1)*pl; sv=1+(fwv-1)*pl
            if P['hold']>0:
                # target-width mode: bring distal section toward a target width that holds to td
                tt=min(t,0.999)
                hu_c=max(np.interp(tt,tb,HU),1e-5); hv_c=max(np.interp(tt,tb,HV),1e-5)
                tu=hu_ref*(1-(1-kuh)*ss(tref,td,t)); tv=hv_ref*(1-(1-kvh)*ss(tref,td,t))
                if t>td:
                    q=min(1.0,(t-td)/(1.0-td)); rp=P['rnd_p']
                    dm=max(0.0,1-q**rp)**(1.0/rp)
                    tu=hu_ref*kuh*dm; tv=hv_ref*kvh*dm
                gu=min(P['wmax'], tu/hu_c); gv=min(P['wmax'], tv/hv_c)
                bl=ss(tref-0.08, tref+0.04, t)
                su=su*(1-bl)+gu*bl; sv=sv*(1-bl)+gv*bl
                if t>td:
                    dlt=lat*(u*(su-1))+dn*(v*(sv-1))
                    if not isth:
                        pass
                    displ[i]+=dlt*infl
                    continue
            dlt=np.zeros(3)
            if t<=td:
                dlt+=lat*(u*(su-1))+dn*(v*(sv-1))
            else:
                # dome: scale so the section follows the dome curve relative to the (widened) section at td
                dm=dome(t)
                hu=np.interp(t,tb,HU); hv_=np.interp(t,tb,HV)
                ku=dm*hu_td*su/max(hu,1e-5); kv=dm*hv_td*sv/max(hv_,1e-5)
                bl=ss(td,td+0.02,t)
                ku2=su*(1-bl)+ku*bl; kv2=sv*(1-bl)+kv*bl
                dlt+=lat*(u*(ku2-1))+dn*(v*(kv2-1))
                if P['tip_ext']>0:
                    dlt+=d*P['tip_ext']*tip_s*ss(td,1.0,t)
            # subtle joint definition: dorsal rise at PIP/DIP + slight sideways DIP
            if not isth and t<td:
                dors=max(0.0, v/max(np.interp(t,tb,HV),1e-5))  # 0 palm side .. 1 dorsal
                dors=min(dors,1.0)
                jd=P['dip']*gauss(t,dip_t,0.055)*(0.25+0.75*dors)
                jp=P['pip']*gauss(t,pip_t,0.06)*(0.25+0.75*dors)
                dlt+=dn*(jd+jp)
                sidew=P['dip_w']*gauss(t,dip_t,0.055)*np.sign(u)*min(1.0,abs(u)/max(np.interp(t,tb,HU),1e-5))
                dlt+=lat*sidew
            displ[i]+=dlt*infl

# apply displacements first (per weld group)
NEW=CO.copy(); maxd=0
for g in groups:
    ds=[displ[i] for i in g if i in displ]
    if not ds: continue
    dd=np.mean(ds,axis=0)
    maxd=max(maxd,float(np.linalg.norm(dd)))
    for i in g: NEW[i]=CO[i]+dd
print('MAXDISP mm', round(maxd*1000,2))
if P['dome_h']>0:
    # normals of the displaced mesh (for cap detection)
    for i in range(N): me.vertices[i].co=NEW[i]
    me.update()
    VN=np.array([tuple(v.normal) for v in me.vertices])
    dm_max=0
    for side in 'lr':
        HF=HandFrame(arm,side); sgn=1.0 if side=='l' else -1.0
        side_groups=[g for g in groups if CO[g[0]][0]*sgn>0]
        side_idx=[g[0] for g in side_groups]
        for f in FINGERS:
            ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
            members=[i for i in side_idx if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
            def loc2(i):
                p=NEW[i]; s_,c_,d_,_=closest_on_polyline(p,ch)
                if s_>=total-1e-9: s_=total+(p-ch[3]).dot(dl); c_=ch[3]+dl*(s_-total); d_=dl
                return s_, c_, d_
            tip_s=max(loc2(i)[0] for i in members)
            rr=[]
            for i in members:
                s_,c_,d_=loc2(i)
                if 0.86<=s_/tip_s<=0.92: rr.append(np.linalg.norm((NEW[i]-c_)-d_*(NEW[i]-c_).dot(d_)))
            R=float(np.mean(rr))
            cnt=0
            for g in side_groups:
                i=g[0]
                wfi=sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))
                if wfi<0.5: continue
                s_,c_,d_=loc2(i); t=s_/tip_s
                if t<0.90: continue
                na=float(np.mean([VN[k] for k in g],axis=0).dot(d_))
                cap=ss(0.30,0.70,na)*ss(0.92,0.955,t)
                if cap<=0: continue
                rv=NEW[i]-c_; rad=np.linalg.norm(rv-d_*rv.dot(d_))
                rho=min(1.0, rad/R)
                h=P['dome_h']*R*max(0.0,1-rho**P['dome_q'])*cap
                for k in g: NEW[k]=NEW[k]+d_*h
                dm_max=max(dm_max,h); cnt+=1
            print('DOME', side, f, 'R mm %.2f'%(R*1000), 'verts', cnt)
    print('DOME max mm', round(dm_max*1000,2))
if P['ts_it']>0:
    # Taubin smoothing of tip caps, weights fade in from ts to ts+0.025, full on cap
    adj=defaultdict(set)
    hvs=set(hv)
    for e in me.edges:
        a,b=e.vertices
        if a in hvs and b in hvs: adj[a].add(b); adj[b].add(a)
    TW=np.zeros(N)
    for side in 'lr':
        HF=HandFrame(arm,side); sgn=1.0 if side=='l' else -1.0
        side_idx=[g[0] for g in groups if CO[g[0]][0]*sgn>0]
        for f in FINGERS:
            ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
            members=[i for i in side_idx if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
            def s_of(i):
                p=NEW[i]; s_,c_,d_,_=closest_on_polyline(p,ch)
                if s_>=total-1e-9: s_=total+(p-ch[3]).dot(dl)
                return s_
            tip_s=max(s_of(i) for i in members)
            for i in side_idx:
                wfi=sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))
                if wfi<0.5: continue
                t=s_of(i)/tip_s
                TW[i]=max(TW[i], ss(P['ts'],P['ts']+0.025,t))
    # weld groups move together: average weights per group, smooth on group reps
    rep={}
    for gi,g in enumerate(groups):
        for i in g: rep[i]=g[0]
    gadj=defaultdict(set)
    for a,ns in adj.items():
        for b in ns:
            if rep[a]!=rep[b]: gadj[rep[a]].add(rep[b])
    GW={g[0]: float(np.mean([TW[i] for i in g])) for g in groups}
    X={g[0]: NEW[g[0]].copy() for g in groups}
    for it in range(P['ts_it']):
        for fac in (P['ts_lam'], P['ts_mu']):
            Y={}
            for k,nb_ in gadj.items():
                if GW[k]<=0 or not nb_: Y[k]=X[k]; continue
                m=np.mean([X[j] for j in nb_],axis=0)
                Y[k]=X[k]+fac*GW[k]*(m-X[k])
            X=Y
    mv=0
    for g in groups:
        d=X[g[0]]-NEW[g[0]]; mv=max(mv,float(np.linalg.norm(d)))
        for i in g: NEW[i]=NEW[i]+d
    print('TIP SMOOTH max move mm', round(mv*1000,2), 'n weighted', int((GW and sum(1 for v in GW.values() if v>0))))

for i in range(N):
    basis.data[i].co=NEW[i]
    me.vertices[i].co=NEW[i]
me.update()
for o in list(bpy.data.objects):
    if '_nail_' in o.name.lower():
        bpy.data.objects.remove(o, do_unlink=True); print('removed nail', )
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.has_custom_normals:
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        try: bpy.ops.mesh.customdata_custom_splitnormals_clear(); print('cleared', o.name)
        except Exception as e: print('fail', o.name, e)
        o.select_set(False)
print('nails present:', [o.name for o in bpy.data.objects if '_nail_' in o.name.lower()])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
