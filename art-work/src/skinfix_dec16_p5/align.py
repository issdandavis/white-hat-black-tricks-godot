import numpy as np, sys, json
from scipy.spatial import cKDTree
def icp_head(A, Bw, crop=0.25, iters=60):
    top=Bw[:,2].max(); hb=Bw[Bw[:,2]>top-crop]
    s0=(Bw[:,2].max()-Bw[:,2].min())/(A[:,2].max()-A[:,2].min()) if False else 1.0
    # init: scale to match top, use head widths
    At=A[:,2].max()
    s=1.0; R=np.eye(3)
    for k in range(3):
        ha=A[A[:,2]>At-crop/s]
        t=np.array([hb[:,0].mean()-s*ha[:,0].mean(), hb[:,1].mean()-s*ha[:,1].mean(), top-s*At])
        cur=s*ha@R.T+t
        for it in range(iters):
            d,i=cKDTree(hb).query(cur); tgt=hb[i]
            keep=d<np.percentile(d,85)
            X=ha[keep]; Y=tgt[keep]
            mx=X.mean(0); my=Y.mean(0); Xc=X-mx; Yc=Y-my
            U,S,Vt=np.linalg.svd(Xc.T@Yc); D=np.eye(3); D[2,2]=np.sign(np.linalg.det(Vt.T@U.T))
            R=Vt.T@D@U.T; s=(S*np.diag(D)).sum()/(Xc**2).sum(); t=my-s*R@mx
            cur=s*ha@R.T+t
    d,_=cKDTree(cur).query(hb)
    return s,R,t,d
if __name__=="__main__":
    for c in sys.argv[1:]:
        A=np.load('/tmp/p5/mpfb_orig_%s.npy'%c); D=np.load('/tmp/p5/p3_%s.npz'%c); C=c.capitalize()
        Bw=D[C+'_Body|co']
        s,R,t,d=icp_head(A,Bw)
        print(c,'s %.4f'%s,'t',np.round(t,4),'rotdev %.4f'%np.abs(R-np.eye(3)).max(),'resid med %.5f p95 %.5f max %.5f'%(np.median(d),np.percentile(d,95),d.max()))
        np.savez('/tmp/p5/align_%s.npz'%c,s=s,R=R,t=t)
