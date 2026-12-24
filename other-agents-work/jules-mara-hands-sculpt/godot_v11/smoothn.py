import json,struct,sys
import numpy as np
def load(fn):
    d=open(fn,'rb').read()
    l=struct.unpack('<I',d[12:16])[0]
    j=json.loads(d[20:20+l]); binoff=20+l+8
    def acc(i):
        a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]
        o=binoff+bv.get('byteOffset',0)+a.get('byteOffset',0)
        comp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        dt={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32}[a['componentType']]
        return np.frombuffer(d,dtype=dt,count=a['count']*comp,offset=o).reshape(a['count'],comp).astype(float)
    for nd in j['nodes']:
        if 'mesh' in nd:
            for p in j['meshes'][nd['mesh']]['primitives']:
                if 'Skin' in j['materials'][p['material']]['name']:
                    return acc(p['attributes']['POSITION']),acc(p['attributes']['NORMAL']),acc(p['indices']).astype(int).ravel().reshape(-1,3)
for fn in sys.argv[1:]:
    pos,n,tri=load(fn)
    key=np.round(pos,6); uq,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
    fn_=np.cross(pos[tri[:,1]]-pos[tri[:,0]],pos[tri[:,2]]-pos[tri[:,0]])
    area=np.linalg.norm(fn_,axis=1); fnu=fn_/np.maximum(area[:,None],1e-12)
    T=inv[tri]
    edges={}
    for f in range(len(T)):
        for a,b in [(0,1),(1,2),(2,0)]:
            edges.setdefault(tuple(sorted((T[f,a],T[f,b]))),[]).append(f)
    # for each interior edge, dihedral, and how much the shading normal differs across the edge on each side
    res=[]
    for e,fs in edges.items():
        if len(fs)!=2: continue
        dih=np.degrees(np.arccos(np.clip(fnu[fs[0]]@fnu[fs[1]],-1,1)))
        # normals at the two edge vertices on each side
        jumps=[]
        for vtx in e:
            ns=[]
            for f in fs:
                for k in range(3):
                    if inv[tri[f,k]]==vtx: ns.append(n[tri[f,k]])
            if len(ns)==2:
                jumps.append(np.degrees(np.arccos(np.clip(ns[0]@ns[1],-1,1))))
        res.append((dih, np.mean(jumps) if jumps else 0))
    res=np.array(res)
    hi=res[res[:,0]>15]
    print(f"{fn}: interior edges {len(res)}; edges dihedral>15deg: {len(hi)}; on those, normal jump across edge median {np.median(hi[:,1]):.1f} (dihedral median {np.median(hi[:,0]):.1f}); ratio jump/dihedral median {np.median(hi[:,1]/np.maximum(hi[:,0],1e-6)):.2f}; all edges ratio median {np.median(res[:,1]/np.maximum(res[:,0],1e-6)):.2f}")
    # normal variation within faces: are corner normals equal per face?
    varr=np.degrees(np.arccos(np.clip((n[tri[:,0]]*n[tri[:,1]]).sum(1),-1,1)))
    print('   angle between corner normals within a triangle median', np.median(varr).round(2), 'p90', np.percentile(varr,90).round(2))
