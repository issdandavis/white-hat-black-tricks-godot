exec(open('tsweep.py').read().split("if mode=='img':")[0])
P=apply(cfg0)
Z=fpts('pinky','r',P,(2,3))
pr=[proj(p) for p in Z]
k=max(range(len(pr)),key=lambda i:pr[i][1])
print('DBG pinky23 lowest proj',np.round(pr[k]),np.round(Z[k],4),'n',len(Z))
print('DBG tip bone',np.round(proj(bt('pinky_03_r'))), np.round(bt('pinky_03_r'),4))
