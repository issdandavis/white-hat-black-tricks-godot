import json,struct
import numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
  def __init__(s,p):
    d=open(p,'rb').read()
    l=struct.unpack('<I',d[12:16])[0]
    s.j=json.loads(d[20:20+l]); off=20+l
    bl=struct.unpack('<I',d[off:off+4])[0]
    s.bin=d[off+8:off+8+bl]
  def acc(s,i):
    a=s.j['accessors'][i]; bv=s.j['bufferViews'][a['bufferView']]
    dt=np.dtype(CT[a['componentType']]); n=NC[a['type']]
    st=bv.get('byteOffset',0)+a.get('byteOffset',0)
    stride=bv.get('byteStride',dt.itemsize*n)
    out=np.zeros((a['count'],n),dtype=dt)
    for k in range(a['count']):
      out[k]=np.frombuffer(s.bin,dtype=dt,count=n,offset=st+k*stride)
    return out
