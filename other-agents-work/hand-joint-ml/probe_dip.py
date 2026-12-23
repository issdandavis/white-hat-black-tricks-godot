import json, numpy as np, cv2, collections
from features2 import bone_ratio_min
from angles import NAMES, FINGERS
d=json.load(open('tracking/detections_raw.json'))
F=np.load('tracking/F3.npy')
idx={n:i for i,n in enumerate(NAMES)}
sc=np.array([x['score'] for x in d]); bm=np.array([bone_ratio_min(x['world']) for x in d])
ok=(bm>=0.08)&(sc>=0.8)
for fg in FINGERS:
    p=F[:,idx[fg+'_pip_flex']]; dd=F[:,idx[fg+'_dip_flex']]
    m=ok
    print(fg,'corr pip-dip',np.corrcoef(p[m],dd[m])[0,1].round(2), 'frac dip<-25', (dd[m]<-25).mean().round(3), 'median dip when pip>40', np.median(dd[m&(p>40)]).round(1), 'median dip when pip<15', np.median(dd[m&(p<15)]).round(1))
    for cat in ['typing','sign_language','mudra','counting']:
        mc=m&np.array([x['category']==cat for x in d])
        print('    ',cat,'frac dip<-25',(dd[mc]<-25).mean().round(3))
rng=np.random.default_rng(7)
neg=np.where(ok&(F[:,idx['pinky_dip_flex']]<-40))[0]
pos=np.where(ok&(F[:,idx['pinky_dip_flex']]>35)&(F[:,idx['pinky_pip_flex']]>40))[0]
pick=list(rng.choice(neg,9,replace=False))+list(rng.choice(pos,9,replace=False))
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
    cv2.putText(c,f"{x['category'][:6]} s{x['score']:.2f}",(3,14),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,255,0),1)
    cv2.putText(c,f"ppip{F[k,idx['pinky_pip_flex']]:.0f} pdip{F[k,idx['pinky_dip_flex']]:.0f} mdip{F[k,idx['middle_dip_flex']]:.0f}",(3,30),cv2.FONT_HERSHEY_SIMPLEX,0.42,(255,255,0),1)
    tiles.append(c)
rows=[np.hstack(tiles[i:i+6]) for i in range(0,18,6)]
cv2.imwrite('tracking/probe_dip.jpg',np.vstack(rows))
