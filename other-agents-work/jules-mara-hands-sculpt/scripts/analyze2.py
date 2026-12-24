import bpy, sys
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
path = sys.argv[-1]
arm, body = import_char(path)
me = body.data
hv = subdivide_hands(body)
groups = weld_groups(me, hv)
W = bone_weights(body)
for side in 'r':
    HF = HandFrame(arm, side)
    print("dorsal_n", HF.dorsal_n.round(3), "palm_n", HF.palm_n.round(3))
    for f in ['middle','thumb']:
        names = [f"{f}_0{j}_{side}" for j in (1,2,3)]
        ch = HF.chains[f]
        rows=defaultdict(list)
        for g in groups:
            i=g[0]; p=np.array(me.vertices[i].co)
            if p[0] > 0: continue
            w = sum(W[i].get(n,0) for n in names)
            if w < 0.6: continue
            s,c,d,total = closest_on_polyline(p, ch)
            r = p-c
            dn = HF.dorsal_n - d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
            v = r.dot(dn)
            n = np.array(me.vertices[i].normal)
            rows[int(s/total*10)].append((v, n.dot(dn), r.dot(HF.palm_n)))
        for k in sorted(rows):
            a=np.array(rows[k])
            dors = a[a[:,1] > 0.5]; palm = a[a[:,1] < -0.5]
            print(f, k/10, "n", len(a), "dorsal-facing verts v range", dors[:,0].min().round(4) if len(dors) else None, dors[:,0].max().round(4) if len(dors) else None,
                  "| palm-facing v range", palm[:,0].min().round(4) if len(palm) else None, palm[:,0].max().round(4) if len(palm) else None)
