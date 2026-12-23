import json, numpy as np, cv2
from angles import NAMES
D=json.load(open('tracking/hands_clean.json'))
names=D['names']; R=D['records']
X=np.array([[np.nan if v is None else v for v in r['feat']] for r in R],float)
idx={n:i for i,n in enumerate(names)}
conn=[(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]
def crop(k,label):
    x=R[k]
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
    cv2.putText(c,label,(3,14),cv2.FONT_HERSHEY_SIMPLEX,0.42,(255,255,0),1)
    return c
rng=np.random.default_rng(2)
tiles=[]
for fg in ['middle','pinky']:
    ids=np.where(X[:,idx[fg+'_pip_flex']]>80)[0]
    for k in rng.choice(ids,6,replace=False):
        tiles.append(crop(k,f"{fg} pip{X[k,idx[fg+'_pip_flex']]:.0f} dip{X[k,idx[fg+'_dip_flex']]:.0f} mcp{X[k,idx[fg+'_mcp_flex']]:.0f}"))
    ids=np.where((X[:,idx[fg+'_pip_flex']]>30)&(X[:,idx[fg+'_pip_flex']]<50))[0]
    for k in rng.choice(ids,3,replace=False):
        tiles.append(crop(k,f"{fg} pip{X[k,idx[fg+'_pip_flex']]:.0f} dip{X[k,idx[fg+'_dip_flex']]:.0f} mcp{X[k,idx[fg+'_mcp_flex']]:.0f}"))
rows=[np.hstack(tiles[i:i+6]) for i in range(0,18,6)]
cv2.imwrite('tracking/probe_hi.jpg',np.vstack(rows))
