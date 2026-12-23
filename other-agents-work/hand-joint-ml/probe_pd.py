import json, numpy as np, cv2, collections
from features2 import bone_ratio_min
from angles import NAMES, FINGERS
d=json.load(open('tracking/detections_raw.json'))
F=np.load('tracking/F3.npy')
idx={n:i for i,n in enumerate(NAMES)}
pipdip=[idx[f'{f}_{j}'] for f in FINGERS for j in ['pip_flex','dip_flex']]
sc=np.array([x['score'] for x in d]); bm=np.array([bone_ratio_min(x['world']) for x in d])
ok=(bm>=0.08)&(sc>=0.8)
bad=ok&((F[:,pipdip]<-20)|(F[:,pipdip]>125)).any(1)
ids=np.where(bad)[0]
print(len(ids), collections.Counter(d[k]['category'] for k in ids))
# which joint causes
for j in pipdip:
    print(NAMES[j], int(((F[ids,j]<-20)|(F[ids,j]>125)).sum()))
rng=np.random.default_rng(5)
pick=rng.choice(ids,18,replace=False)
conn=[(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]
tiles=[]
for k in pick:
    x=d[k]
    im=cv2.imread(x['frame']); h,w=im.shape[:2]
    pts=np.array([[p[0]*w,p[1]*h] for p in x['lm']])
    x0,y0=pts.min(0); x1,y1=pts.max(0); s=max(x1-x0,y1-y0)*0.7
    cx,cy=(x0+x1)/2,(y0+y1)/2
    for a,b in conn: cv2.line(im,tuple(pts[a].astype(int)),tuple(pts[b].astype(int)),(0,255,0),2)
    for j,p in enumerate(pts): cv2.circle(im,tuple(p.astype(int)),3,(0,0,255),-1)
    X0,Y0=int(max(0,cx-s-40)),int(max(0,cy-s-40)); X1,Y1=int(min(w,cx+s+40)),int(min(h,cy+s+40))
    c=im[Y0:Y1,X0:X1]
    if c.size==0: c=np.zeros((10,10,3),np.uint8)
    c=cv2.resize(c,(220,220))
    worst=max(pipdip,key=lambda j: max(-20-F[k,j], F[k,j]-125))
    cv2.putText(c,f"{x['category'][:6]} s{x['score']:.2f}",(3,14),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,255,0),1)
    cv2.putText(c,f"{NAMES[worst][:12]} {F[k,worst]:.0f}",(3,30),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,255,0),1)
    tiles.append(c)
rows=[np.hstack(tiles[i:i+6]) for i in range(0,18,6)]
cv2.imwrite('tracking/probe_pd.jpg',np.vstack(rows))
