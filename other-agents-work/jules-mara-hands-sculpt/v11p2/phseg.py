src=open('v11p2/phone_place_spread.py').read()
head=src.split("box((12, 12, 0.08)")[0]
exec(head)
print('axes x',np.round(x,3),'up',np.round(up,3),'n',np.round(n,3),'Wd/2',Wd/2,'L/2',L/2,'T/2',T/2)
def loc(p):
    d=np.asarray(p)-center; return np.array([d@x, d@up, d@n])*1000
def wv(v,f):
    return sum(g.weight for g in v.groups if vg.get(g.group,'').startswith(f) and vg.get(g.group,'').endswith('_'+side))
for f in ['index','middle','ring','pinky','thumb']:
    pts=[np.array(arm.matrix_world@arm.pose.bones[f'{f}_0{j}_{side}'].head) for j in (1,2,3)]+[np.array(arm.matrix_world@arm.pose.bones[f'{f}_03_{side}'].tail)]
    print('%-6s'%f,' | '.join('(%5.1f %5.1f %5.1f)'%tuple(loc(p)) for p in pts))
    for j in (1,2,3):
        ids=[v.index for v in body.data.vertices if wsum(v,[f+'_0%d'%j])>0.6]
        if not ids: continue
        L=np.array([loc(P[i]) for i in ids])
        print('    seg%d skin x[%.1f %.1f] up[%.1f %.1f] n[%.1f %.1f] nverts %d'%(j,L[:,0].min(),L[:,0].max(),L[:,1].min(),L[:,1].max(),L[:,2].min(),L[:,2].max(),len(ids)))
