import sys, os, json
sys.argv=['x']
SRC=open('baby_growth.py').read()
age=float(os.environ.get('AGE','0'))
T_=os.environ.get('TGT','ANG')
for v in json.loads(os.environ.get('VARS','[{}]')):
    exec(open('offline/solid_preview.py').read().split("if __name__")[0])
    exec(SRC)
    Dd={'ANG':ANG,'CRAWL':ANG_CRAWL,'UP':ANG_UPRIGHT}[T_]
    for k,val in v.items(): Dd[k]=val
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    P=parts(st)
    print(v)
    for key,side in [('cranium','C'),('face','C'),('pelvis','C'),('femur','L'),('shank','L'),('foot','L'),('humerus','L'),('forearm','L'),('hand','L'),('rib1','L'),('rib6','L')]:
        ns=P.get((key,side),[])
        if not ns: continue
        V=np.vstack([st[n] for n in ns])
        print('   %-8s c(y %+.3f z %+.3f)  y %+.3f..%+.3f  z %+.3f..%+.3f'%(key,V[:,1].mean(),V[:,2].mean(),V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max()))
