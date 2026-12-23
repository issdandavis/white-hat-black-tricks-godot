import json, numpy as np, collections
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import Ridge

D=json.load(open('tracking/hands_clean.json'))
names=D['names']; R=D['records']
X=np.array([[np.nan if v is None else v for v in r['feat']] for r in R],float)
videos=np.array([r['video'] for r in R]); cats=np.array([r['category'] for r in R])
idx={n:i for i,n in enumerate(names)}
FG=['index','middle','ring','pinky']
FLEX=[f'{f}_{j}' for f in FG for j in ['mcp_flex','pip_flex','dip_flex']]
SPR=[f'{f}_spread' for f in FG]
TH=['thumb_mcp_flex','thumb_ip_flex','thumb_cmc_palmar','thumb_cmc_across']
OUT=FLEX+SPR+TH   # 20 outputs (thumb_cmc_flex is derived, dropped)

# held-out videos: whole clips, spread across categories
TEST_VIDEOS=['Touch_Typing_example._Monkeytype_160WPM+.webm','ASL_Video_Series-_Managing_Stress_and_Anxiety.webm',
             'Double_hand_gestures_lesson_in_Bharatanatyam_dance_(2019).webm','Woman_counting_on_fingers.webm',
             'Clean_hands_short.webm','HandWaveExample.webm']
is_test=np.isin(videos,TEST_VIDEOS)
print('train',(~is_test).sum(),'test',is_test.sum(), collections.Counter(cats[is_test]))

# impute missing spreads with train median (only for spread columns)
Xf=X[:, [idx[n] for n in OUT]].copy()
col={n:i for i,n in enumerate(OUT)}
spread_missing=np.isnan(Xf)
train_med=np.nanmedian(Xf[~is_test],axis=0)
for j in range(Xf.shape[1]):
    m=np.isnan(Xf[:,j]); Xf[m,j]=train_med[j]

# ---------- controls ----------
# per-finger curl: first principal component of that finger's MCP/PIP/DIP (fit on train), scaled 0..1 by train 2nd..98th pct
curl_models={}
C=np.zeros((len(Xf),4))
for k,f in enumerate(FG):
    cols=[col[f'{f}_{j}'] for j in ['mcp_flex','pip_flex','dip_flex']]
    p=PCA(1).fit(Xf[~is_test][:,cols])
    if p.components_[0].sum()<0: p.components_*=-1
    s=p.transform(Xf[:,cols])[:,0]
    lo,hi=np.percentile(s[~is_test],[2,98])
    curl_models[f]=dict(mean=p.mean_.tolist(), comp=p.components_[0].tolist(), lo=float(lo), hi=float(hi), evr=float(p.explained_variance_ratio_[0]))
    C[:,k]=(s-lo)/(hi-lo)
spread_in=np.stack([Xf[:,col[f'{f}_spread']] for f in FG],1)
thumb_in=np.stack([Xf[:,col[t]] for t in TH],1)
U=np.concatenate([C, spread_in, thumb_in],1)   # 12 controls
CTRL=[f'{f}_curl' for f in FG]+[f'{f}_spread' for f in FG]+TH

def err_report(pred, true, mask_rows):
    e=np.abs(pred-true)
    # ignore spread errors where spread was missing
    res={}
    fl=[col[n] for n in FLEX]; sp=[col[n] for n in SPR]; th=[col[n] for n in TH]
    res['flex_mae']=float(e[np.ix_(mask_rows,fl)].mean())
    sm=mask_rows[:,None] & ~spread_missing[:,sp]
    res['spread_mae']=float(e[:,sp][sm].mean())
    res['thumb_mae']=float(e[np.ix_(mask_rows,th)].mean())
    allm=np.ones_like(e,bool); allm[:,sp]= ~spread_missing[:,sp]
    mm=mask_rows[:,None]&allm
    res['all_mae']=float(e[mm].mean())
    res['all_rmse']=float(np.sqrt((e[mm]**2).mean()))
    return res

results={}
te=np.where(is_test)[0]; tr=np.where(~is_test)[0]
tm=is_test

# Model A: linear decoder from 12 controls
Wa, *_=np.linalg.lstsq(np.c_[U[tr],np.ones(len(tr))], Xf[tr], rcond=None)
predA=np.c_[U,np.ones(len(U))]@Wa
results['linear_12ctrl']=err_report(predA,Xf,tm)

# Model B: quadratic decoder
pf=PolynomialFeatures(2, include_bias=True)
Ptr=pf.fit_transform(U[tr]); Pall=pf.transform(U)
rg=Ridge(alpha=1.0).fit(Ptr,Xf[tr])
predB=rg.predict(Pall)
results['quadratic_12ctrl']=err_report(predB,Xf,tm)

# Model C: small MLP decoder
mlp=MLPRegressor(hidden_layer_sizes=(48,48), activation='tanh', max_iter=3000, random_state=0, alpha=1e-3)
mu,sd=U[tr].mean(0),U[tr].std(0)+1e-9
mlp.fit((U[tr]-mu)/sd, Xf[tr])
predC=mlp.predict((U-mu)/sd)
results['mlp_12ctrl']=err_report(predC,Xf,tm)

# Fewer controls: 4 curls + 1 spread (mean spread) + 2 thumb (thumb mcp+ip)? -> "small set"
# Model D: 7 controls = 4 curls + mean spread + thumb_mcp + thumb opposition (cmc_palmar)
U7=np.c_[C, np.nanmean(spread_in,1), thumb_in[:,0], thumb_in[:,2]]
p7=PolynomialFeatures(2).fit(U7[tr])
rg7=Ridge(alpha=1.0).fit(p7.transform(U7[tr]),Xf[tr])
predD=rg7.predict(p7.transform(U7))
results['quadratic_7ctrl']=err_report(predD,Xf,tm)

# PCA baselines (unsupervised pose manifold) with same number of dims
for k in [7,12]:
    p=PCA(k).fit(Xf[tr]); rec=p.inverse_transform(p.transform(Xf))
    results[f'pca_{k}']=err_report(rec,Xf,tm)
pca_full=PCA().fit(Xf[tr])
evr=np.cumsum(pca_full.explained_variance_ratio_)
print('PCA cumulative variance:', evr.round(3)[:12])

for k,v in results.items(): print(f"{k:18s}", {a:round(b,2) for a,b in v.items()})

# per-category test errors for the chosen model
for c in sorted(set(cats[tm])):
    m=tm&(cats==c)
    print('  test cat',c, m.sum(), {a:round(b,2) for a,b in err_report(predB,Xf,m).items()})

np.savez('model_arrays.npz', Xf=Xf, U=U, C=C, is_test=is_test, spread_missing=spread_missing)
json.dump(dict(results=results, curl_models=curl_models, OUT=OUT, CTRL=CTRL, test_videos=TEST_VIDEOS,
               pca_cumvar=evr.tolist()), open('model_eval_raw.json','w'), indent=1)
