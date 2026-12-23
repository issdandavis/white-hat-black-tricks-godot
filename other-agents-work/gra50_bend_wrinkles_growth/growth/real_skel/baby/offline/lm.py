import sys, os
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
for age in [float(x) for x in os.environ.get('AGES','-0.5,0').split(',')]:
    st,s_,H=stage_np(N,age); morph_skull(st,age)
    pre={k:v.copy() for k,v in st.items()}
    J0=joint_points(pre)
    # track joint points by nearest vertex? just compute via transforms not available; approximate by bone endpoints
    pose_baby(st,age)
    P=parts(st)
    def ends(S,key,top=True):
        V=np.vstack([S[n] for s in 'L' for n in P.get((key,s),[])])
        sel = V[:,2] > np.percentile(V[:,2],95) if top else V[:,2] < np.percentile(V[:,2],5)
        return V[sel].mean(0)
    # use hip/knee from pre-pose mapping is hard; print bone centroids in side coords (y,z)
    print('age',age)
    for key in ['femur','shank','foot','humerus','forearm','hand','pelvis','cranium','face']:
        ks=[(key,'L')] if key not in ('pelvis','cranium','face') else [(key,'C')]
        V=np.vstack([st[n] for k in ks for n in P.get(k,[])])
        print('  %-8s centroid y %+.3f z %+.3f   yrange %+.3f..%+.3f zrange %+.3f..%+.3f'%(key,V[:,1].mean(),V[:,2].mean(),V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max()))
