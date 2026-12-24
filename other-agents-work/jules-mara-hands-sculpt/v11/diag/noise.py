import bpy, numpy as np
from collections import defaultdict
o=bpy.data.objects['Jules_Body']; me=o.data
hg={g.index for g in o.vertex_groups if any(k in g.name for k in ['hand_','index_','middle_','ring_','pinky_','thumb_'])}
hw=np.array([sum(g.weight for g in v.groups if g.group in hg) for v in me.vertices])
P=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices])
nb=defaultdict(set)
for e in me.edges:
    a,b=e.vertices; nb[a].add(b); nb[b].add(a)
hv=np.nonzero(hw>0.3)[0]
lap=[];ndev=[]
for i in hv:
    ns=list(nb[i]); avg=P[ns].mean(0); L=np.mean([np.linalg.norm(P[j]-P[i]) for j in ns])
    lap.append(np.linalg.norm(avg-P[i])/L)
    an=N[ns].mean(0); an/=np.linalg.norm(an)+1e-12
    ndev.append(np.degrees(np.arccos(np.clip(an@N[i],-1,1))))
lap=np.array(lap); ndev=np.array(ndev)
print('LAPLACE rel: median',np.median(lap).round(3),'p90',np.percentile(lap,90).round(3),'p99',np.percentile(lap,99).round(3))
print('NORMAL dev from neighbour avg deg: median',np.median(ndev).round(2),'p90',np.percentile(ndev,90).round(2),'p99',np.percentile(ndev,99).round(2))
# valence
val=np.array([len(nb[i]) for i in hv]); print('valence median',np.median(val),'hist',np.bincount(val)[:12].tolist())
# quad?
print('poly sizes', np.bincount([len(p.vertices) for p in me.polygons])[:8].tolist())
