import bpy, sys
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
M=np.array(body.matrix_world)
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])@M[:3,:3].T+M[:3,3]
hv=set(hand_vert_indices(me)); W=bone_weights(body)
print('FILE', bpy.data.filepath.split('/')[-1])
HF=HandFrame(arm,'r')
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    fw={i: sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3)) for i in hv if CO[i][0]<0}
    ids=set(i for i in fw if fw[i]>0.25)
    polys=[p for p in me.polygons if all(v in ids for v in p.vertices)]
    # local frames per face
    faces=[]; depth=[]; tt=[]; palmness=[]
    tip=None
    info={}
    for i in ids:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
        info[i]=(s,c,dn)
    tip=max(x[0] for x in info.values())
    rec=[]
    for p in polys:
        vs=list(p.vertices); c0=np.mean([CO[v] for v in vs],axis=0)
        n=np.array(p.normal); 
        # normal in world
        n=M[:3,:3]@n
        s,c,dn=info[vs[0]]
        rec.append((s/tip, c0, n/np.linalg.norm(n), dn, vs))
    # palm faces: normal pointing palmward (-dn)
    palm=[r for r in rec if r[2].dot(-r[3])>0.3]
    print(f, 'finger faces', len(rec), 'palm faces', len(palm))
    # self-intersection / proximity: for each palm face centre, cast short ray inward? simpler: distance from face centre to nearest non-adjacent face
    verts=[tuple(x) for x in CO]
    bvh=BVHTree.FromPolygons(verts,[tuple(p.vertices) for p in me.polygons], all_triangles=False)
    poly_index={p.index:k for k,p in enumerate(me.polygons)}
    hits=[]
    for r in palm:
        pass
    # check palm faces whose centre is within 0.6mm of another face not sharing vertices
    close=[]
    for p in polys:
        c0=np.mean([CO[v] for v in p.vertices],axis=0)
        vs=set(p.vertices)
        for (loc,nor,idx,dist) in bvh.find_nearest_range(tuple(c0), 0.0006):
            q=me.polygons[idx]
            if q.index==p.index or (vs & set(q.vertices)): continue
            close.append((p.index, idx, dist*1000))
    print('   palm/finger faces with a non-adjacent face within 0.6mm:', len(close))
    for c in close[:6]: print('     ', c)
    # signed: is any face centre inside? count faces facing opposite neighbour
    # normal flip detection: neighbouring faces with opposite normals
    ef={}
    for p in polys:
        for ek in p.edge_keys: ef.setdefault(ek,[]).append(p)
    flips=0; worst=[]
    for ek,ps in ef.items():
        if len(ps)==2:
            a=np.array(ps[0].normal); b=np.array(ps[1].normal)
            ang=np.degrees(np.arccos(np.clip(a.dot(b),-1,1)))
            if ang>100: flips+=1; worst.append(round(ang))
    print('   adjacent face pairs with dihedral > 100deg (folds):', flips, sorted(worst)[-5:])
    # palm normal tilt along t: angle between face normal and -dn, signed along finger direction
    rows={}
    for (t,c0,n,dn,vs) in palm:
        fw_dir = dl
        tilt = np.degrees(np.arctan2(n.dot(fw_dir), n.dot(-dn)))
        rows.setdefault(round(t/0.03)*0.03, []).append(tilt)
    line=[]
    for k in sorted(rows):
        if 0.05<k<0.95: line.append('%.2f:%+.0f'%(k, np.median(rows[k])))
    print('   palm normal tilt along finger (deg, + = facing tip):', ' '.join(line))
