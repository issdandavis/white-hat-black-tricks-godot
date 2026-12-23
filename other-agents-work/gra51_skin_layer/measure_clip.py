import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import *
for who, cloth in [('jules', ['Jules_Hoodie', 'Jules_Jeans']), ('mara', ['Mara_Top', 'Mara_Pants', 'Mara_Apron'])]:
    D = np.load(f'/workspace/gra51_skin_layer/data/{who}.npz')
    W = who.capitalize()
    poses = sorted(set(k.split('|')[1] for k in D.files if '|' in k and not k.startswith('pose_bones') and not k.endswith(('bone_idx','bone_w'))))
    for pose in poses:
        body = Body(D[f'{W}_Body|{pose}'], D[f'{W}_Body|tris'])
        out = []
        for c in cloth:
            C = D[f'{c}|{pose}']
            s, _, j = body.query(C)
            near = s < 0.06  # only cloth near the body
            st = clip_stats(body, C, 0.0, near)
            pct = np.percentile(s[near] * 1000, [1, 5, 25, 50]) if near.any() else [0]*4
            out.append(f"{c}: near={near.sum()} inside={st['n_clip']} maxpen={st['max_pen_mm']:.1f}mm pct_gap_mm={np.round(pct,1).tolist()}")
        print(who, pose, ' | '.join(out))
