import json, numpy as np, cv2
exec(open('train_model.py').read().split('# Model A')[0].replace("D=json.load","D=json.load"))
cm=np.mean(C,1)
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
rng=np.random.default_rng(4)
tiles=[]
for lo,hi in [(0.95,1.01),(0.0,0.08)]:
    ids=np.where((cm>=lo)&(cm<hi))[0]
    for k in rng.choice(ids,6,replace=False):
        tiles.append(crop(k,f"curl{cm[k]:.2f} mpip{Xf[k,col['middle_pip_flex']]:.0f} mdip{Xf[k,col['middle_dip_flex']]:.0f}"))
# side views: hands where fingers are seen from the side? skip
rows=[np.hstack(tiles[i:i+6]) for i in range(0,12,6)]
cv2.imwrite('tracking/probe_fist.jpg',np.vstack(rows))
