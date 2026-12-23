import json, struct, numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
    b=open(p,'rb').read()
    n=struct.unpack('<I',b[12:16])[0]
    j=json.loads(b[20:20+n]); off=20+n
    bn=struct.unpack('<I',b[off:off+4])[0]
    return j, b[off+8:off+8+bn]
def acc(j,bin_,i):
    a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]
    dt=np.dtype(CT[a['componentType']]); c=NC[a['type']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    stride=bv.get('byteStride',dt.itemsize*c)
    if stride==dt.itemsize*c:
        return np.frombuffer(bin_,dt,a['count']*c,o).reshape(a['count'],c)
    out=np.zeros((a['count'],c),dt)
    for k in range(a['count']): out[k]=np.frombuffer(bin_,dt,c,o+k*stride)
    return out
