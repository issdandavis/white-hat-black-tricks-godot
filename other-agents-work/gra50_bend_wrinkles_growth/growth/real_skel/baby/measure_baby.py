import json, numpy as np
from np_stage import *
exec(open('baby_growth.py').read())
rows = []
for a in [-0.5, 0.0, 0.75, 1.5, 4.0, 8.0, 13.0, 18.0]:
    st, s, H = stage_np(N, a)
    P = parts(st)
    cran0 = cat(st, P[('cranium','C')]); 
    face0 = cat(st, [n for n in P[('face','C')] if 'mandible' in n.lower() or 'maxilla' in n.lower()])
    hf0, _ = head_fraction(st)
    cw0 = cran0[:,0].max()-cran0[:,0].min(); ch0 = cran0[:,2].max()-cran0[:,2].min(); fh0 = face0[:,2].max()-face0[:,2].min()
    morph_skull(st, a)
    P = parts(st)
    cran = cat(st, P[('cranium','C')]); face = cat(st, [n for n in P[('face','C')] if 'mandible' in n.lower() or 'maxilla' in n.lower()])
    hf1, Hs = head_fraction(st)
    cw1 = cran[:,0].max()-cran[:,0].min(); ch1 = cran[:,2].max()-cran[:,2].min(); fh1 = face[:,2].max()-face[:,2].min()
    straight_h = measure(st)['height_m']
    pi = pose_baby(st, a)
    m = measure(st)
    r = dict(age=a, stature_m=round(H,3), head_frac_old=round(float(hf0),3), head_frac_new_straight=round(float(hf1),3),
             target=round(prop(a)[0],3),
             cranium_w_ratio=round(float(cw1/cw0),3), cranium_h_ratio=round(float(ch1/ch0),3), face_h_ratio=round(float(fh1/fh0),3),
             cranium_over_face_old=round(float(ch0/fh0),3), cranium_over_face_new=round(float(ch1/fh1),3),
             curl=round(curl_amount(a),2), posed_height_m=round(m['height_m'],3), straight_height_m=round(straight_h,3))
    rows.append(r); print(r)
json.dump(rows, open('baby_proportions.json','w'), indent=1)
