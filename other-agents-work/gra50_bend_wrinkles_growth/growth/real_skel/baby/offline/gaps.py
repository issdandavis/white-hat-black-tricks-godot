import os, sys, numpy as np

exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=float(sys.argv[1]) if len(sys.argv)>1 else -0.5
st,s,H=stage_np(N,age)
P=parts(st)
head=P[('cranium','C')]+P[('face','C')]
def gap(stage, a, b):
    A=stage[a]; B=stage[b]
    d=np.array([np.sqrt(((B-a)**2).sum(1)).min() for a in A[::3]])
    return np.sort(d)[:max(5,len(d)//50)].mean()
pairs=[]
for i,a in enumerate(head):
    for b in head[i+1:]:
        g=gap(st,a,b)
        if g<0.004: pairs.append((a,b,g))
before={ (a,b):g for a,b,g in pairs}
morph_skull(st,age)
for a,b,g in pairs:
    g2=gap(st,a,b)
    print('%-28s %-28s before %.2f mm after %.2f mm'%(a.split('|')[1], b.split('|')[1], g*1000, g2*1000))
