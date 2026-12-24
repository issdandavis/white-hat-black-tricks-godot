import json,struct,glob,sys
import numpy as np
def glb(fn):
    d=open(fn,'rb').read()
    l=struct.unpack('<I',d[12:16])[0]
    j=json.loads(d[20:20+l]); binoff=20+l+8
    def acc(i):
        a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]
        o=binoff+bv.get('byteOffset',0)+a.get('byteOffset',0)
        comp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        dt={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32}[a['componentType']]
        return np.frombuffer(d,dtype=dt,count=a['count']*comp,offset=o).reshape(a['count'],comp).astype(float)
    out={}
    for nd in j['nodes']:
        if 'mesh' in nd:
            m=j['meshes'][nd['mesh']]
            for p in m['primitives']:
                mat=j['materials'][p['material']]['name']
                if 'Skin' in mat or 'Nail' in mat:
                    out[nd['name']]=(acc(p['attributes']['POSITION']),acc(p['attributes']['NORMAL']),acc(p['indices']).astype(int).ravel())
    return out
def nn(A,B):
    res=np.zeros(len(A))
    for s in range(0,len(A),256):
        d=((A[s:s+256,None,:]-B[None,:,:])**2).sum(-1)
        res[s:s+256]=np.sqrt(d.min(1))
    return res
pre=sys.argv[1] if len(sys.argv)>1 else 'dump'
for tag,fn in [('J','assets/jules.glb'),('M','assets/mara.glb')]:
    g=glb(fn)
    for f in sorted(glob.glob(f'{pre}_{tag}_*.bin')):
        name=f[len(f'{pre}_{tag}_'):-4]
        b=open(f,'rb').read()
        nv,ni=struct.unpack('<II',b[:8]); o=8
        v=np.frombuffer(b,np.float32,nv*3,o).reshape(-1,3).astype(float); o+=nv*12
        n=np.frombuffer(b,np.float32,nv*3,o).reshape(-1,3).astype(float); o+=nv*12
        idx=np.frombuffer(b,np.uint32,ni,o).astype(int).reshape(-1,3)
        gp,gn,gi=g[name]
        d2=nn(v,gp)
        dist=nn(np.hstack([v,n*0.001]),np.hstack([gp,gn*0.001]))
        fn_=np.cross(v[idx[:,1]]-v[idx[:,0]],v[idx[:,2]]-v[idx[:,0]])
        fn_/=np.maximum(np.linalg.norm(fn_,axis=1)[:,None],1e-12)
        ang=np.concatenate([np.degrees(np.arccos(np.clip((n[idx[:,k]]*fn_).sum(1),-1,1))) for k in range(3)])
        print(f"{tag} {name}: verts {nv} idx {ni} pos match maxdist {d2.max():.6f}; (pos,normal) match median {np.median(dist):.5f} frac unmatched(>1e-4) {(dist>1e-4).mean():.3f} | angle(godot normal, face normal) median {np.median(ang):.1f} p90 {np.percentile(ang,90):.1f} frac<2deg {(ang<2).mean():.3f}", flush=True)
