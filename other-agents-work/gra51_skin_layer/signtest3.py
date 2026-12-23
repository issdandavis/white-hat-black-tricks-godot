import numpy as np, sys, time
exec(open('/workspace/gra51_skin_layer/signtest.py').read().split('for who, act')[0])
from mathutils.kdtree import KDTree
tot = {}
for who in ['jules', 'mara']:
    W = who.capitalize()
    cloths = {'jules': ['Jules_Hoodie', 'Jules_Jeans'], 'mara': ['Mara_Top', 'Mara_Pants', 'Mara_Apron']}[who]
    D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
    for act in ['idle', 'walk', 'run', 'talk_explain', 'vault', 'jump', 'idle_relaxed']:
        frames = D['frames|' + act]
        stats = {c: [0, 0, 0, 0] for c in cloths}
        L = None
        for fi in range(0, len(frames), 2):
            V = D[f'{W}_Body|' + act][fi].astype(np.float64); T = D[f'{W}_Body|tris']
            L = SkinLayer(V, T, 0.0)
            bm = boundary_mask_w(len(L.VW), L.TW); BV = L.VW[bm]
            kd = KDTree(len(BV))
            for i, p in enumerate(BV): kd.insert(tuple(p), i)
            kd.balance()
            for c in cloths:
                C = D[c + '|' + act][fi].astype(np.float64)
                cp=[];nn=[];dd=[]
                for p in C:
                    loc, n, f, d = L.bvh.find_nearest(tuple(p)); cp.append(loc); nn.append(n); dd.append(d)
                cp=np.array(cp); nn=np.array(nn); dd=np.array(dd)
                sgn = np.sign(np.einsum('ij,ij->i', C - cp, nn))
                db = np.array([kd.find(tuple(p))[2] for p in cp])
                idx = np.where(dd < 0.012)[0]
                if not len(idx): continue
                ins = L.inside(C[idx])
                dis = (np.where(ins, -1, 1) != sgn[idx])
                stats[c][0] += int(dis.sum()); stats[c][1] += int((dis & (db[idx] > 0.002)).sum())
                stats[c][2] += int(ins.sum()); stats[c][3] += len(idx)
        for c in cloths:
            s = stats[c]
            print(who, act, c, 'disagree(<12mm)', s[0], 'disagree away from rim', s[1], 'inside', s[2], 'near', s[3], flush=True)

