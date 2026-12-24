import bpy, sys, numpy as np, bmesh
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
if True:
  pass
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
CO=np.array([tuple(v.co) for v in me.vertices])
hv=set(hand_vert_indices(me)); W=bone_weights(body)
HF=HandFrame(arm,'r'); pn=np.array(HF.palm_n); pn/=np.linalg.norm(pn)
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
print('FILE', bpy.data.filepath.split('/')[-1])
f='middle'
ch=[np.array(x) for x in HF.chains[f]]
seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3))>0.3 and CO[i][0]<0]
def S(i):
    p=CO[i]; s,c,dd,_=closest_on_polyline(p,ch)
    if s>=total-1e-9: s=total+(p-ch[3]).dot(dl)
    return s/total
Ss={i:S(i) for i in ids}
# longitudinal neighbors: neighbors whose s differs more than lateral
rows=[]
for i in ids:
    v=bm.verts[i]
    nb=[e.other_vert(v).index for e in v.link_edges]
    # discrete laplacian
    lap=np.mean([CO[j] for j in nb],axis=0)-CO[i]
    n=np.array(v.normal)
    rows.append((Ss[i], lap.dot(n)*1e6, i))
rows.sort()
# bin
ts=np.arange(0.1,1.0,0.02)
line=[]
for tc in ts:
    vals=[r[1] for r in rows if abs(r[0]-tc)<0.012]
    line.append(np.mean(vals) if vals else np.nan)
print('mean laplacian.normal (um):')
print(' '.join('%5.1f'%q for q in line))
print(' '.join('%5.2f'%q for q in ts))
# palm only
d=(ch[3]-ch[0]); d/=np.linalg.norm(d)
pv=pn-d*pn.dot(d); pv/=np.linalg.norm(pv)
line=[]
for tc in ts:
    vals=[]
    for s,l,i in rows:
        if abs(s-tc)<0.012:
            p=CO[i]; _,c,_,_=closest_on_polyline(p,ch)
            if (p-c).dot(pv)>0.5*np.linalg.norm(p-c): vals.append(l)
    line.append(np.mean(vals) if vals else np.nan)
print('palm laplacian:')
print(' '.join('%5.1f'%q for q in line))
