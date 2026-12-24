import bpy, sys, numpy as np, bmesh
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
M=np.array(body.matrix_world)
CO=np.array([tuple(v.co) for v in me.vertices])@M[:3,:3].T+M[:3,3]
hv=set(hand_vert_indices(me)); W=bone_weights(body)
print('FILE', bpy.data.filepath.split('/')[-1], 'custom normals', me.has_custom_normals)
bm=bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table()
side='r'; HF=HandFrame(arm,side)
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3 and CO[i][0]<0]
    def S(i):
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl)
        return s
    tip=max(S(i) for i in ids)
    rows=[]
    for e in bm.edges:
        a,b=e.verts[0].index,e.verts[1].index
        if a not in ids or b not in ids or len(e.link_faces)!=2: continue
        t=(S(a)+S(b))/2/tip
        if t<0.6: continue
        ang=np.degrees(e.calc_face_angle(0))
        rows.append((t,ang,a,b))
    rows.sort(key=lambda r:-r[1])
    print(f, 'sharpest distal edges (t, angle deg):', ', '.join('%.3f/%.0f'%r[:2] for r in rows[:8]))
    # histogram of sharp edges by t
    bins={}
    for t,ang,a,b in rows:
        if ang>25:
            k=round(t*20)/20; bins[k]=bins.get(k,0)+1
    print('   edges >25deg by t:', sorted(bins.items()))
