import json,struct,sys
import numpy as np
def load(p):
    b=open(p,'rb').read()
    ln=struct.unpack('<I',b[12:16])[0]
    j=json.loads(b[20:20+ln])
    off=20+ln
    blen=struct.unpack('<I',b[off:off+4])[0]
    bin_=b[off+8:off+8+blen]
    return j, bin_
CT={5126:('<f4',4),5123:('<u2',2),5125:('<u4',4),5121:('<u1',1)}
def acc(j,bin_,i):
    a=j['accessors'][i]
    bv=j['bufferViews'][a['bufferView']]
    dt,sz=CT[a['componentType']]
    ncomp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    start=bv.get('byteOffset',0)+a.get('byteOffset',0)
    stride=bv.get('byteStride', sz*ncomp)
    out=np.zeros((a['count'],ncomp),dtype=dt)
    for k in range(a['count']):
        out[k]=np.frombuffer(bin_,dtype=dt,count=ncomp,offset=start+k*stride)
    return out
for p in sys.argv[1:]:
    j,bin_=load(p)
    print('==',p)
    nodes=j['nodes']
    for ni,n in enumerate(nodes):
        nm=n.get('name','')
        if 'Cap' in nm and 'mesh' in n:
            m=j['meshes'][n['mesh']]
            pts=[]
            for pr in m['primitives']:
                pts.append(acc(j,bin_,pr['attributes']['POSITION']))
            P=np.concatenate(pts)
            print(nm, 'verts', len(P), 'min', np.round(P.min(0),4), 'max', np.round(P.max(0),4), 'mats', [j['materials'][pr['material']]['name'] if 'material' in pr else None for pr in m['primitives']])
