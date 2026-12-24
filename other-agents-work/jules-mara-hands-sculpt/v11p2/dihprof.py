import bpy, sys, numpy as np, bmesh
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
CO=np.array([tuple(v.co) for v in me.vertices])
hv=set(hand_vert_indices(me)); W=bone_weights(body)
HF=HandFrame(arm,'r')
bm=bmesh.new(); bm.from_mesh(me)
print('FILE', bpy.data.filepath.split('/')[-1])
for f in ['index','middle','thumb']:
    ch=[np.array(x) for x in HF.chains[f]]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=set(i for i in hv if sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3))>0.3 and CO[i][0]<0)
    def S(i):
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl)
        return s/total
    bins={}
    for e in bm.edges:
        a,b=e.verts[0].index,e.verts[1].index
        if a not in ids or b not in ids or len(e.link_faces)!=2: continue
        # transverse edge: edge direction perpendicular to finger axis
        ed=CO[b]-CO[a]; L=np.linalg.norm(ed)
        if L<1e-9: continue
        t=(S(a)+S(b))/2
        ang=np.degrees(e.calc_face_angle(0))
        k=round(t*25)/25
        bins.setdefault(k,[]).append(ang)
    ks=sorted(bins)
    print(f, 'len %.1f'%(total*1000))
    print('  t     ', ' '.join('%4.2f'%k for k in ks))
    print('  mean  ', ' '.join('%4.1f'%np.mean(bins[k]) for k in ks))
    print('  p90   ', ' '.join('%4.1f'%np.percentile(bins[k],90) for k in ks))
    print('  max   ', ' '.join('%4.0f'%np.max(bins[k]) for k in ks))
