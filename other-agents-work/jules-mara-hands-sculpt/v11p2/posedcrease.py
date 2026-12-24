import bpy, sys, numpy as np, bmesh
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
n=np.load(sys.argv[sys.argv.index('--')+1])
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
M=np.array(body.matrix_world)
CO0=np.array([tuple(v.co) for v in me.vertices])@M[:3,:3].T+M[:3,3]
# rest coords in npz are local; use local mapping
L=np.array([tuple(v.co) for v in me.vertices])
print('rest local vs npz rest maxdiff', np.abs(L-n['rest']).max() if L.shape==n['rest'].shape else 'shape')
hv=set(hand_vert_indices(me)); W=bone_weights(body)
bm=bmesh.new(); bm.from_mesh(me)
side='r'; HF=HandFrame(arm,side)
for key in ['rest','posed']:
  CO=n[key]
  print('==',key)
  for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3 and CO0[i][0]<0]
    def S(i):
        p=CO0[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl)
        return s
    tip=max(S(i) for i in ids)
    # normals per face from coords
    bm.verts.ensure_lookup_table()
    rows=[]
    for e in bm.edges:
        a,b=e.verts[0].index,e.verts[1].index
        if a not in ids or b not in ids or len(e.link_faces)!=2: continue
        t=(S(a)+S(b))/2/tip
        if t<0.5: continue
        ns=[]
        for fc in e.link_faces:
            vs=[CO[v.index] for v in fc.verts]
            ns.append(np.cross(vs[1]-vs[0],vs[2]-vs[0]))
        c=np.dot(*ns)/max(np.linalg.norm(ns[0])*np.linalg.norm(ns[1]),1e-15)
        ang=np.degrees(np.arccos(np.clip(c,-1,1)))
        rows.append((t,ang))
    bins={}
    for t,ang in rows:
        if ang>25:
            k=round(t*20)/20; bins[k]=bins.get(k,0)+1
    top=sorted(rows,key=lambda r:-r[1])[:5]
    print(f, 'edges>25 by t', sorted(bins.items()), 'sharpest', ', '.join('%.3f/%.0f'%r for r in top))
