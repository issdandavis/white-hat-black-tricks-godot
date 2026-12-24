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
                    return acc(p['attributes']['POSITION']),acc(p['indices']).astype(int).ravel().reshape(-1,3), acc(p['attributes']['JOINTS_0']), acc(p['attributes']['WEIGHTS_0']), j
pos,tri,J,W,j=load(sys.argv[1])
names=[j['nodes'][x]['name'] for x in j['skins'][0]['joints']]
key=np.round(pos,6); uq,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
T=inv[tri]
for side in ['r']:
  for fing in ['middle','index','ring']:
    js=[i for i,nm in enumerate(names) if nm.startswith(fing) and nm.endswith('_'+side)]
    w=np.zeros(len(pos))
    for k in range(4): w+=np.where(np.isin(J[:,k],js),W[:,k],0)
    sel=np.zeros(len(uq),bool); sel[inv[w>0.6]]=True
    fv=sel[T].all(1)
    verts=np.unique(T[fv]);
    edges=set()
    for t in T[fv]:
        for a,b in [(0,1),(1,2),(2,0)]: edges.add(tuple(sorted((t[a],t[b]))))
    print(sys.argv[1].split('/')[-1], fing, side, 'verts', len(verts), 'tris', fv.sum(), 'joints', [names[i] for i in js])
