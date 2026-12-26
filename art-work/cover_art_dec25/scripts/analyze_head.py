import numpy as np, sys
who=sys.argv[1]
d=np.load(f'work/{who.lower()}_eval.npz')
E1=d[f'{who}_Eye_L__V'].mean(0); E2=d[f'{who}_Eye_R__V'].mean(0)
M=d[f'{who}_Mouth__V'].mean(0)
C=(E1+E2)/2
right=(E1-E2); right/=np.linalg.norm(right)  # L eye minus R eye = character's left? check later
up=np.array([0,0,1.0])
fwd=np.cross(right, up); fwd/=np.linalg.norm(fwd)
if np.dot(M-C, fwd)<0: fwd=-fwd
up=np.cross(fwd,right); up/=np.linalg.norm(up)
print('C',C.round(4),'right',right.round(3),'fwd',fwd.round(3),'up',up.round(3))
V=d[f'{who}_Body__V']; W=d['bodyweights']
L=np.stack([(V-C)@right,(V-C)@fwd,(V-C)@up],1)
h=W[:,0]>0.5
print('head local bbox', L[h].min(0).round(3), L[h].max(0).round(3))
for nm in [k[:-3] for k in d.files if k.endswith('__V') and 'Hair' in k or k.endswith('__V') and 'Cap' in k]:
    P=d[nm+'__V']; PL=np.stack([(P-C)@right,(P-C)@fwd,(P-C)@up],1)
    print(nm, 'local bbox', PL.min(0).round(3), PL.max(0).round(3))
# head profile: for slices of z, front-most fwd
for z in np.arange(-0.10,0.14,0.01):
    m=h&(np.abs(L[:,2]-z)<0.005)&(np.abs(L[:,0])<0.02)
    if m.sum(): print(f'z {z:+.3f} front fwd {L[m,1].max():+.3f} back {L[m,1].min():+.3f}')
for z in np.arange(-0.08,0.12,0.02):
    m=h&(np.abs(L[:,2]-z)<0.008)&(np.abs(L[:,1])<0.02)
    if m.sum(): print(f'z {z:+.3f} side x max {np.abs(L[m,0]).max():+.3f}')
np.savez(f'work/{who.lower()}_frame.npz', C=C,right=right,fwd=fwd,up=up)
