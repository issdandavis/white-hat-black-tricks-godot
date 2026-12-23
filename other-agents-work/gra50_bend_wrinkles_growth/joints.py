import sys, json, numpy as np
from glb import *
def qang(q1,q2):
    d=np.abs(np.sum(q1*q2,axis=-1)).clip(0,1)
    return np.degrees(2*np.arccos(d))
def measure(path, clips=None):
    j,b=load(path)
    nodes=j['nodes']; names=[n.get('name','') for n in nodes]
    parent={}
    for i,n in enumerate(nodes):
        for c in n.get('children',[]): parent[c]=i
    res={}
    for an in j.get('animations',[]):
        nm=an.get('name')
        if clips and not any(nm.endswith(c) for c in clips): continue
        info={}
        for c in an['channels']:
            if c['target']['path']!='rotation': continue
            ni=c['target']['node']; bn=names[ni]
            s=an['samplers'][c['sampler']]
            t=acc(j,b,s['input'])[:,0]; q=acc(j,b,s['output']).astype(float)
            if s.get('interpolation')=='CUBICSPLINE': q=q[1::3]
            # angle relative to first key
            var=float(qang(q,q[:1]).max())
            rng=float(np.degrees(2*np.arccos(np.abs(np.sum(q*q,axis=1)).clip(0,1))).max())
            info[bn]=dict(keys=len(t),var=round(var,2))
        res[nm]=info
    return res, names
if __name__=='__main__':
    path=sys.argv[1]; clips=sys.argv[2].split(',') if len(sys.argv)>2 else None
    res,names=measure(path,clips)
    fing=[n for n in names if any(n.startswith(f) for f in ('index','middle','ring','pinky','thumb'))]
    for nm,info in res.items():
        print('==',nm)
        for bn in sorted(k for k in info if k in fing):
            print(f"  {bn:14s} keys {info[bn]['keys']:3d} max change from start {info[bn]['var']:6.2f} deg")
        others={k:v['var'] for k,v in info.items() if k not in fing}
        top=sorted(others.items(), key=lambda x:-x[1])[:5]
        print('  non-finger top motion:', top)
