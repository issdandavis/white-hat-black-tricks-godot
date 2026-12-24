import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
M=np.array(body.matrix_world)
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])@M[:3,:3].T+M[:3,3]
hv=list(hand_vert_indices(me)); W=bone_weights(body)
print('FILE', bpy.data.filepath.split('/')[-1])
# adjacency
adj={}
for e in me.edges:
    a,b=e.vertices; adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
HF=HandFrame(arm,'r')
for f in ['index','middle','ring']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    fw={i: sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3)) for i in hv if CO[i][0]<0}
    ids=[i for i in fw if fw[i]>0.3]
    info={}
    for i in ids:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        r=p-c; u=r.dot(lat); v=r.dot(dn)
        info[i]=(s, np.degrees(np.arctan2(u,-v)), -v)  # palm depth = -v
    tip=max(x[0] for x in info.values())
    # palm centre strip
    strip=[i for i in ids if info[i][2]>0 and abs(info[i][1])>140]
    strip.sort(key=lambda i: info[i][0])
    ts=np.array([info[i][0]/tip for i in strip]); hs=np.array([info[i][2]*1000 for i in strip])
    # bin by t at fine resolution
    tb=np.arange(0.05,0.97,0.025)
    hb=[]
    for tc in tb:
        m=np.abs(ts-tc)<0.015
        hb.append(np.median(hs[m]) if m.sum() else np.nan)
    hb=np.array(hb)
    print(f, 'PALM? strip depth (mm) by t, step .025 from .05:')
    print('   t:', ' '.join('%.2f'%x for x in tb))
    print('   h:', ' '.join('%4.1f'%x if not np.isnan(x) else '   .' for x in hb))
    # longitudinal neighbour spacing on strip: distances between consecutive strip verts along t
    dsr=np.diff(np.unique(np.round(ts,4)))
    print('   median t-spacing between strip rings %.4f (%.2f mm)'%(np.median(dsr), np.median(dsr)*tip*1000), 'n strip', len(strip))
    # high-frequency roughness: deviation of each strip vertex from local linear fit over +-0.06 t
    dev=[]
    for k in range(len(ts)):
        m=np.abs(ts-ts[k])<0.06
        if m.sum()>=4:
            c=np.polyfit(ts[m],hs[m],2); dev.append(hs[k]-np.polyval(c,ts[k]))
    dev=np.array(dev)
    print('   strip roughness rms mm %.3f  max %.3f'%(np.sqrt(np.mean(dev**2)), np.abs(dev).max()))
    # edge length stats on palm side
    el=[]
    for i in strip:
        for j in adj.get(i,[]):
            if j in info: el.append(np.linalg.norm(CO[i]-CO[j])*1000)
    print('   palm edge len mm median %.2f min %.2f max %.2f'%(np.median(el),min(el),max(el)))
