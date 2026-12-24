import bpy, sys
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
path = sys.argv[-1]; 
arm, body = import_char(path)
me = body.data
hv = subdivide_hands(body)
print("hand verts after subdiv", len(hv))
groups = weld_groups(me, hv)
print("welded", len(groups))
W = bone_weights(body)
for side in 'lr':
    HF = HandFrame(arm, side)
    sgn = 1 if side=='l' else -1
    for f in FINGERS:
        names = [f"{f}_0{j}_{side}" for j in (1,2,3)]
        pts = []
        for g in groups:
            i = g[0]
            w = sum(W[i].get(n,0) for n in names)
            p = np.array(me.vertices[i].co)
            if w > 0.5 and (p[0]*sgn > 0):
                pts.append((p, w))
        ch = HF.chains[f]
        rows = []
        samples = defaultdict(list)
        tip_ext = -1e9
        for p, w in pts:
            s, c, d, total = closest_on_polyline(p, ch)
            r = p - c
            lat = np.cross(d, HF.dorsal_n); lat /= np.linalg.norm(lat)
            dn = HF.dorsal_n - d*HF.dorsal_n.dot(d); dn /= np.linalg.norm(dn)
            u = r.dot(lat); v = r.dot(dn)
            tip_ext = max(tip_ext, (p - ch[-1]).dot((ch[-1]-ch[-2])/np.linalg.norm(ch[-1]-ch[-2])))
            samples[int(s/total*20)].append((u, v, np.linalg.norm(r)))
        seglen = [np.linalg.norm(ch[i+1]-ch[i]) for i in range(3)]
        out = []
        for k in sorted(samples):
            arr = np.array(samples[k])
            out.append(f"{k/20:.2f}:n{len(arr)} u[{arr[:,0].min()*1000:.1f},{arr[:,0].max()*1000:.1f}] v[{arr[:,1].min()*1000:.1f},{arr[:,1].max()*1000:.1f}]")
        print(side, f, "len", round(sum(seglen)*1000,1), "joints@", [round(x/sum(seglen),2) for x in np.cumsum(seglen)], "tipext", round(tip_ext*1000,1))
        print("   " + " | ".join(out))
