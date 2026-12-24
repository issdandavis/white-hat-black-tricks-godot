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
                mat=j['materials'][p['material']]['name']
                if 'Skin' in mat:
                    return acc(p['attributes']['POSITION']),acc(p['attributes']['NORMAL']),acc(p['indices']).astype(int).ravel().reshape(-1,3), acc(p['attributes']['JOINTS_0']), acc(p['attributes']['WEIGHTS_0']), j
for fn in sys.argv[1:]:
    pos,n,tri,J,W,j=load(fn)
    # hand verts: joints named hand/thumb/index/middle/ring/pinky with weight>0.5
    names=[j['nodes'][x]['name'] for x in j['skins'][0]['joints']]
    hj=[i for i,nm in enumerate(names) if any(k in nm.lower() for k in ['hand','thumb','index','middle','ring','pinky'])]
    w=np.zeros(len(pos))
    for k in range(J.shape[1]):
        w+=np.where(np.isin(J[:,k],hj),W[:,k],0)
    hv=w>0.5
    # weld
    key=np.round(pos,6); uq,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
    T=inv[tri]
    fn_=np.cross(pos[tri[:,1]]-pos[tri[:,0]],pos[tri[:,2]]-pos[tri[:,0]])
    fn_/=np.maximum(np.linalg.norm(fn_,axis=1)[:,None],1e-12)
    edges={}
    for f in range(len(T)):
        for a,b in [(0,1),(1,2),(2,0)]:
            e=tuple(sorted((T[f,a],T[f,b]))); edges.setdefault(e,[]).append(f)
    dih=[];hand=[]
    for e,fs in edges.items():
        if len(fs)==2:
            a=np.degrees(np.arccos(np.clip(fn_[fs[0]]@fn_[fs[1]],-1,1)))
            dih.append(a)
            if hv[tri[fs[0]]].all(): hand.append(a)
    dih=np.array(dih); hand=np.array(hand)
    ht=hv[tri].all(1)
    el=np.linalg.norm(pos[tri[ht][:,1]]-pos[tri[ht][:,0]],axis=1)
    print(f"{fn}: verts {len(pos)} welded {len(uq)} tris {len(tri)} handverts {hv.sum()} handtris {ht.sum()} | dihedral all: median {np.median(dih):.1f} p90 {np.percentile(dih,90):.1f} | HAND dihedral median {np.median(hand):.1f} p90 {np.percentile(hand,90):.1f} frac>25deg {(hand>25).mean():.3f} | hand edge median {np.median(el)*1000:.2f}mm")
