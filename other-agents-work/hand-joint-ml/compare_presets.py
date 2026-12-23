import json, numpy as np
exec(open('train_model.py').read().split('# Model A')[0])
PRESETS = {
    "relaxed": {"index": (14, 20, 12), "middle": (20, 26, 16), "ring": (26, 32, 20), "pinky": (32, 38, 24), "adduct": 7.0, "thumb": (6, 4, 3, 16)},
    "gesture": {"index": (8, 12, 8), "middle": (12, 16, 10), "ring": (16, 20, 12), "pinky": (20, 24, 15), "adduct": 8.0, "thumb": (5, 4, 3, 14)},
    "wave":    {"index": (6, 9, 6), "middle": (8, 11, 7), "ring": (10, 13, 8), "pinky": (12, 15, 9), "adduct": 8.0, "thumb": (6, 4, 3, 12)},
    "typing":  {"index": (22, 34, 18), "middle": (24, 36, 20), "ring": (26, 38, 22), "pinky": (28, 40, 24), "adduct": 6.0, "thumb": (5, 4, 3, 10)},
    "phone":   {"index": (30, 42, 24), "middle": (34, 46, 26), "ring": (38, 50, 28), "pinky": (42, 54, 30), "adduct": 5.0, "thumb": (24, 12, 6, 0)},
    "grip":    {"index": (40, 55, 35), "middle": (45, 60, 38), "ring": (50, 64, 40), "pinky": (55, 68, 42), "adduct": 5.0, "thumb": (22, 14, 8, 4)},
}
def preset_vec(p):
    v=[]
    for f in FG: v+= list(p[f])
    return np.array(v,float)
fl=[col[n] for n in FLEX]
# nearest real pose distance (flex only) within same category, for reference
out={}
catmap={'typing':'typing','wave':'wave','phone':'phone','gesture':'sign_language','relaxed':None}
for pn,p in PRESETS.items():
    pv=preset_vec(p)
    for c in ['typing','sign_language','mudra','counting','wave','phone','handwashing','hand_motion']:
        m=cats==c
        d=np.abs(Xf[m][:,fl]-pv).mean()
        out.setdefault(pn,{})[c]=round(float(d),2)
for pn in out: print(f"{pn:8s}", out[pn])
# data median pose per category
med={}
for c in sorted(set(cats)):
    m=cats==c
    med[c]={n: round(float(np.nanmedian(X[m, idx[n]])),1) for n in FLEX+SPR+TH}
    print(c, 'flex', [med[c][n] for n in FLEX], 'spread', [med[c][n] for n in SPR], 'thumb', [med[c][n] for n in TH])
# how close is each preset to the category median pose (flex)
for pn,c in [('typing','typing'),('wave','wave'),('phone','phone'),('gesture','sign_language'),('relaxed','hand_motion')]:
    pv=preset_vec(PRESETS[pn]); mv=np.array([med[c][n] for n in FLEX])
    print(pn,'vs median',c,'flex MAE',np.abs(pv-mv).mean().round(2), 'preset',pv.tolist(),'median',mv.tolist())
json.dump(dict(preset_mae_to_category=out, category_medians=med), open('preset_compare.json','w'), indent=1)
