import bpy, numpy as np, sys
from mathutils.bvhtree import BVHTree
sys.path.insert(0, '/workspace/gra51_skin_layer')
who = sys.argv[sys.argv.index('--') + 1]
W = who.capitalize()
cloths = {'jules': ['Jules_Hoodie', 'Jules_Jeans', 'Jules_Strap_L', 'Jules_Strap_R'], 'mara': ['Mara_Top', 'Mara_Pants', 'Mara_Apron']}[who]
D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
acts = [k.split('|')[1] for k in D.files if k.startswith('frames|')]
TB = D[f'{W}_Body|tris']
res = {}
for act in acts:
    rows = []
    for fi in range(len(D['frames|' + act])):
        V = D[f'{W}_Body|{act}'][fi].astype(np.float64)
        bb = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in TB], all_triangles=True)
        row = []
        for c in cloths:
            C = D[f'{c}|{act}'][fi].astype(np.float64)
            cb = BVHTree.FromPolygons([tuple(v) for v in C], [tuple(t) for t in D[f'{c}|tris']], all_triangles=True)
            ov = bb.overlap(cb)
            btris = len(set(a for a, b in ov)); ctris = len(set(b for a, b in ov))
            row.append((len(ov), ctris))
        rows.append(row)
    res[act] = np.array(rows)
    arr = res[act]
    for ci, c in enumerate(cloths):
        x = arr[:, ci, 0]
        print(who, act, c, 'frames_with_intersection', int((x > 0).sum()), '/', len(x), 'max_overlap_pairs', int(x.max()), 'worst_frame', float(D['frames|' + act][int(x.argmax())]), 'mean_pairs', round(float(x.mean()), 1))
np.savez(f'/workspace/gra51_skin_layer/data/{who}_survey.npz', **res)
