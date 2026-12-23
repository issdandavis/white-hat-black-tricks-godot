import sys, os, json
sys.argv=['x']
from PIL import Image, ImageDraw
SRC=open('baby_growth.py').read()
age=float(os.environ.get('AGE','0'))
vars_=json.loads(os.environ.get('VARS','[{}]'))
tiles=[]
for v in vars_:
    exec(open('offline/solid_preview.py').read().split("if __name__")[0])
    exec(SRC)
    T_=os.environ.get('TGT','ANG')
    Dd={'ANG':ANG,'CRAWL':ANG_CRAWL,'UP':ANG_UPRIGHT}[T_]
    for k,val in v.items(): Dd[k]=val
    st,s_,H=stage_np(N,age)
    morph_skull(st,age)
    P=parts(st)
    def cen(S,key,side):
        return np.vstack([S[n] for n in P.get((key,side),[])]).mean(0)
    J=joint_points(st)
    pts={'hip':J[('hip','L')],'knee':J[('knee','L')],'ankle':J[('ankle','L')],'shoulder':J[('shoulder','L')],'elbow':J[('elbow','L')],'wrist':J[('wrist','L')]}
    # tag markers: put marker by adding tiny? instead transform markers: store as extra "bones"
    mk={}
    for nm,p in pts.items():
        mk['MK_'+nm]=np.array([p,p+1e-4,p-1e-4])
    st.update({k+'|marker':v for k,v in mk.items()})
    _p=parts
    def parts(stage, _p=_p):
        return _p({k:v for k,v in stage.items() if not k.startswith('MK_')})
    pose_baby(st,age)
    img=splat({k:v2 for k,v2 in st.items() if not k.startswith('MK_')},'side',(700,420))
    # side projection mapping: find by comparing bounds
    allp=np.vstack([v2 for k,v2 in st.items() if not k.startswith('MK_')])
    tiles.append((v,img,st,allp))
# determine mapping: side image x corresponds to y (or -y). We'll draw markers by linear fit using bbox: compute from splat? simpler: draw markers in a separate matplotlib-free way using known convention
S=Image.new('RGB',(700,420*len(tiles)),(0,0,0))
for i,(v,img,st,allp) in enumerate(tiles):
    im=img.convert('RGB')
    S.paste(im,(0,420*i))
    ImageDraw.Draw(S).text((5,420*i+4),json.dumps(v),fill=(255,255,0))
    print(i,v)
    for nm in pts:
        p=st['MK_'+nm+'|marker'].mean(0); print('   %-9s y %+.3f z %+.3f'%(nm,p[1],p[2]))
    for key in ['cranium','face']:
        V=np.vstack([st[n] for n in P.get((key,'C'),[])]); print('   %-9s y %+.3f z %+.3f yrange %+.3f..%+.3f zrange %+.3f..%+.3f'%(key,V[:,1].mean(),V[:,2].mean(),V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max()))
S.save(os.environ.get('OUTP','offline/diag.png'))
