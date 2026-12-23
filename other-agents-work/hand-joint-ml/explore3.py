import json, numpy as np
exec(open('train_model.py').read().split('# Model A')[0])
cm=np.mean(C,1)
for q in [1,5,10,25,50,75,90,95,99]:
    m=np.abs(cm-np.percentile(cm,q))<0.03
    sel=np.where(m)[0]
    print(f"curl pct {q:3d} value {np.percentile(cm,q):.2f} n={m.sum()} flex med", np.median(Xf[m][:,[col[n] for n in FLEX]],0).round(0).astype(int).tolist(), 'spread', np.nanmedian(Xf[m][:,[col[n] for n in SPR]],0).round(0).astype(int).tolist(), collections.Counter(cats[m]).most_common(3))
# spread distribution when fingers straight
st=cm<0.25
print('straight hands',st.sum(), collections.Counter(cats[st]))
print('spread straight pct', [np.nanpercentile(Xf[st,col[n]],[5,50,95]).round(0).tolist() for n in SPR])
