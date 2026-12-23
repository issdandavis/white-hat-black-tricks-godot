import sys, os
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=float(os.environ.get('AGE','-0.5'))
st,s_,H=stage_np(N,age); morph_skull(st,age)
pre={k:v.copy() for k,v in st.items()}
pose_baby(st,age)
P=parts(st)
def c(S,keys): return np.vstack([S[n] for k in keys for n in P.get(k,[])])
for lab,S in (('pre',pre),('posed',st)):
  for nm,keys in [('head',[('cranium','C'),('face','C')]),('cran',[('cranium','C')]),('face',[('face','C')]),('pelvis',[('pelvis','C')]),
                  ('femurL',[('femur','L')]),('shankL',[('shank','L')]),('footL',[('foot','L')]),('humerusL',[('humerus','L')]),('foreL',[('forearm','L')]),('handL',[('hand','L')]),
                  ('ribs',[('rib%d'%k,s) for k in range(1,13) for s in 'LR'])]:
    V=c(S,keys); print(lab,nm,np.round(V.mean(0),3), 'ymin %.3f ymax %.3f zmin %.3f zmax %.3f'%(V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max()))
