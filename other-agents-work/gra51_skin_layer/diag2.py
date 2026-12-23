import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import *
who, pose = sys.argv[1], sys.argv[2]
W = who.capitalize()
D = np.load(f'data/{who}.npz'); Bv = np.load(f'data/{who}_bvh.npz')
V = D[f'{W}_Body|{pose}'].astype(float); T = D[f'{W}_Body|tris']
# boundary loops
from collections import defaultdict
cnt = defaultdict(int)
for t in T:
    for a, b in [(t[0], t[1]), (t[1], t[2]), (t[2], t[0])]:
        cnt[(min(a, b), max(a, b))] += 1
bnd = [e for e, c in cnt.items() if c == 1]
adj = defaultdict(list)
for a, b in bnd: adj[a].append(b); adj[b].append(a)
seen = set(); loops = []
for s in adj:
    if s in seen: continue
    stack = [s]; comp = []
    while stack:
        x = stack.pop()
        if x in seen: continue
        seen.add(x); comp.append(x); stack.extend(adj[x])
    loops.append(comp)
for L in loops:
    P = V[L]; print('boundary loop', len(L), 'center', P.mean(0).round(3), 'radius mm', round(np.linalg.norm(P - P.mean(0), axis=1).mean() * 1000, 1))
cloths = [k.split('|')[0] for k in Bv.files if k.endswith(f'|{pose}|s')]
for c in cloths:
    s = Bv[f'{c}|{pose}|s']; cp = Bv[f'{c}|{pose}|cp']; fi = Bv[f'{c}|{pose}|fi']
    C = D[f'{c}|{pose}']
    ins = s < -1e-5
    # is closest point on a boundary? distance from cp to boundary verts
    bv = np.unique(np.array(bnd))
    tb = cKDTree(V[bv])
    db, _ = tb.query(cp)
    print(c, 'inside', ins.sum(), 'of which cp within 3mm of boundary', ((db < 0.003) & ins).sum(), 'median dist cp->boundary for inside', round(float(np.median(db[ins]) * 1000), 1) if ins.any() else 0)
    deep = ins & (s < -0.05)
    print('   deep(>50mm) inside', deep.sum(), 'median dist cp->boundary', round(float(np.median(db[deep]) * 1000), 1) if deep.any() else 0, 'median |s| mm', round(float(np.median(-s[deep]) * 1000), 1) if deep.any() else 0)
    # ray parity: cast ray from C along +x? use trimesh? just report
