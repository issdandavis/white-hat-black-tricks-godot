import json,struct,hashlib,sys
import numpy as np
def load(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); off=20+n
    return j, b[off+8:]
CT={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def arr(j,bn,i):
    a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]
    dt=np.dtype(CT[a['componentType']]); nc=NC[a['type']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    stride=bv.get('byteStride', dt.itemsize*nc)
    out=np.zeros((a['count'],nc),dtype=dt)
    for k in range(a['count']):
        out[k]=np.frombuffer(bn[o+k*stride:o+k*stride+dt.itemsize*nc],dtype=dt)
    return out
H="/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_hands_sculpt"
for c in ['jules','mara']:
  cur=load('/workspace/college-hacker-game/godot_slice/assets/characters/%s/%s.glb'%(c,c))
  v=load(H+'/v11_wip/meshes/%s_v11_nailfix.glb'%c)
  def mesh_by_node(J, name):
    j,bn=J
    for n in j['nodes']:
        if n.get('name')==name: return j['meshes'][n['mesh']]
  for node in [c.capitalize()+'_Body']:
    pass
  for J,lab in [(cur,'cur'),(v,'v11')]:
    j,bn=J
    sk=j['skins'][0]; jn=[j['nodes'][i]['name'] for i in sk['joints']]
    # body node
    body=[n for n in j['nodes'] if 'mesh' in n and j['meshes'][n['mesh']]['primitives'][0]['attributes'].get('POSITION') is not None and any(j['materials'][p['material']]['name'].endswith('Skin_GLB') for p in j['meshes'][n['mesh']]['primitives'])][0]
    m=j['meshes'][body['mesh']]
    print(c,lab,'body node',body['name'], 'extras', m.get('extras'), 'targets', [t for t in m.get('extras',{}).get('targetNames',[])][:3] if m.get('extras') else None)
    res={}
    for pi,p in enumerate(m['primitives']):
        P=arr(j,bn,p['attributes']['POSITION']); Ji=arr(j,bn,p['attributes']['JOINTS_0']); W=arr(j,bn,p['attributes']['WEIGHTS_0'])
        hand=np.zeros(len(P),bool)
        for k in range(4):
            names=np.array([jn[x] for x in Ji[:,k]])
            isf=np.array([any(s in x for s in ['index','middle','ring','pinky','thumb','hand_']) for x in names])
            hand |= isf & (W[:,k]>0.3)
        res[pi]=(P,hand)
        print('   prim',pi,j['materials'][p['material']]['name'],'verts',len(P),'hand verts',hand.sum(), 'targets',len(p.get('targets',[])))
    globals()[lab]=res
  # compare non-hand verts
  for pi in cur:
    if pi in v:
      A=cur[pi]; B=v[pi]
      if len(A[0])==len(B[0]):
        nh=~A[1]
        d=np.linalg.norm(A[0][nh]-B[0][nh],axis=1)
        dh=np.linalg.norm(A[0][A[1]]-B[0][A[1]],axis=1) if A[1].sum()==B[1].sum() else None
        print('  prim',pi,'nonhand max diff',d.max(),'mean',d.mean(), 'hand diff max', None if dh is None else dh.max())
      else:
        print('  prim',pi,'vert counts differ',len(A[0]),len(B[0]))
        # nearest neighbour
        from scipy.spatial import cKDTree
        t=cKDTree(B[0]); dd,_=t.query(A[0][~A[1]])
        print('   nonhand cur->v11 nearest: max',dd.max(),'mean',dd.mean(), 'p95', np.percentile(dd,95))
