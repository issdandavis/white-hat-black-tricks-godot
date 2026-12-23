import sys, os, json
sys.argv=['x']
SRC=open('baby_growth.py').read()
for v in json.loads(os.environ.get('VARS','[{}]')):
    exec(open('offline/solid_preview.py').read().split("if __name__")[0])
    exec(SRC)
    for k,val in v.items(): ANG[k]=val
    age=0.0
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    P=parts(st)
    out=[]
    for key in ['femur','shank','foot','pelvis']:
        ks=[(key,'L')] if key!='pelvis' else [(key,'C')]
        V=np.vstack([st[n] for k in ks for n in P.get(k,[])])
        out.append('%s y%+.3f z%+.3f'%(key,V[:,1].mean(),V[:,2].mean()))
    print(v, ANG['hip_flex'], ' | '.join(out))
