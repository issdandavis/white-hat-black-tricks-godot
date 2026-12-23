import sys, os
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
def P(st,k,s='Left'):
    return np.vstack([v for n,v in st.items() if k in n.lower() and s in n])
def ext(V,axis,which):
    t=V[:,axis]; q=np.percentile(t,4)
    return V[t<=q].mean(0) if which=='min' else V[t>=np.percentile(t,96)].mean(0)
def ang(a,b,c):
    u=a-b; v=c-b; return np.degrees(np.arccos(np.clip(u@v/np.linalg.norm(u)/np.linalg.norm(v),-1,1)))
for a in [-0.5,0.0]:
    st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
    sk=np.vstack([v for n,v in st.items() if any(k in n.lower() for k in ['parietal','frontal','occipital'])])
    print('age',a,'skull centroid yz',np.round(sk.mean(0)[1:],3))
    fem=P(st,'femur'); tib=P(st,'tibia'); hu=P(st,'humerus')
    fo=np.vstack([P(st,'radius'),P(st,'ulna')])
    hand=np.vstack([v for n,v in st.items() if 'Left' in n and any(k in n.lower() for k in ['metacarpal','capitate','hamate'])])
    foot=np.vstack([P(st,'calcaneus'),P(st,'metatarsal')])
    # lying: proximal femur = end with larger z? unknown; use distance to pelvis
    pel=np.vstack([v for n,v in st.items() if 'hip bone' in n.lower() or 'ilium' in n.lower()])
    print(' pelvis names', [n for n in st if 'hip' in n.lower()][:3])
    for nm,V in [('femur',fem),('tibia',tib),('humerus',hu),('forearm',fo),('hand',hand),('foot',foot)]:
        print('  %-8s y %6.3f..%6.3f  z %6.3f..%6.3f'%(nm,V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max()))
