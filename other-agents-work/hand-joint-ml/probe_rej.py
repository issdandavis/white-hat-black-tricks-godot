import json, numpy as np, cv2, collections
from angles import *
d=json.load(open('tracking/detections_raw.json'))
A=np.load('tracking/A_raw.npy')
idx={n:i for i,n in enumerate(NAMES)}
def bone_stats(world):
    P=np.array(world,float); palm=np.linalg.norm(P[9]-P[0])
    segs=[]
    for ids in list(FINGERS.values())+[THUMB]:
        for a,b in zip(ids[:-1],ids[1:]): segs.append(np.linalg.norm(P[b]-P[a])/palm)
    return min(segs),max(segs)
groups=collections.defaultdict(list)
for k,x in enumerate(d):
    if x['score']<0.8: continue
    mn,mx=bone_stats(x['world'])
    if not bone_ok(x['world']): groups['bone'].append(k); continue
    pipdip=[idx[f'{f}_{j}'] for f in FINGERS for j in ['pip_flex','dip_flex']]
    if (A[k,pipdip]<-20).any() or (A[k,pipdip]>125).any(): groups['pipdip'].append(k); continue
    sp=np.abs(A[k,[idx[f'{f}_spread'] for f in FINGERS]]).max()
    if sp>60: groups['spread'].append(k)
for g,v in groups.items(): print(g,len(v), collections.Counter(d[k]['category'] for k in v))
bs=np.array([bone_stats(x['world']) for x in d]); print('bone min pct',np.percentile(bs[:,0],[1,5,10,25,50]),'max pct',np.percentile(bs[:,1],[50,75,90,95,99]))
rng=np.random.default_rng(3)
pick=[]
for g in ['bone','pipdip','spread']: pick+= [(g,k) for k in rng.choice(groups[g],6,replace=False)]
conn=[(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]
tiles=[]
for g,k in pick:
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
    mn,mx=bone_stats(x['world'])
    cv2.putText(c,f"{g} {x['category'][:6]} s{x['score']:.2f}",(3,14),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,255,0),1)
    cv2.putText(c,f"b{mn:.2f}-{mx:.2f} psp{A[k,idx['pinky_spread']]:.0f}",(3,30),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,255,0),1)
    tiles.append(c)
rows=[np.hstack(tiles[i:i+6]) for i in range(0,18,6)]
cv2.imwrite('tracking/probe_rej.jpg',np.vstack(rows))
