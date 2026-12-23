import json, numpy as np, collections, pickle
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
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
OUT=FLEX+SPR+TH
TEST_VIDEOS=['Touch_Typing_example._Monkeytype_160WPM+.webm','ASL_Video_Series-_Managing_Stress_and_Anxiety.webm',
             'Double_hand_gestures_lesson_in_Bharatanatyam_dance_(2019).webm','Woman_counting_on_fingers.webm',
             'Clean_hands_short.webm','HandWaveExample.webm']
is_test=np.isin(videos,TEST_VIDEOS)
Xf=X[:, [idx[n] for n in OUT]].copy()
col={n:i for i,n in enumerate(OUT)}
spread_missing=np.isnan(Xf)
train_med=np.nanmedian(Xf[~is_test],axis=0)
for j in range(Xf.shape[1]):
    m=np.isnan(Xf[:,j]); Xf[m,j]=train_med[j]
tr=np.where(~is_test)[0]; tm=is_test

def fit_controls(rows):
    cm={}
    C=np.zeros((len(Xf),4))
    for k,f in enumerate(FG):
        cols=[col[f'{f}_{j}'] for j in ['mcp_flex','pip_flex','dip_flex']]
        p=PCA(1).fit(Xf[rows][:,cols])
        if p.components_[0].sum()<0: p.components_*=-1
        s=p.transform(Xf[:,cols])[:,0]
        lo,hi=np.percentile(s[rows],[2,98])
        cm[f]=dict(mean=p.mean_.tolist(), comp=p.components_[0].tolist(), lo=float(lo), hi=float(hi), evr=float(p.explained_variance_ratio_[0]))
        C[:,k]=np.clip((s-lo)/(hi-lo),-0.15,1.15)
    U=np.concatenate([C, Xf[:,[col[s] for s in SPR]], Xf[:,[col[t] for t in TH]]],1)
    return cm,C,U

def errors(pred,true,rows):
    e=np.abs(pred-true)
    fl=[col[n] for n in FLEX]; sp=[col[n] for n in SPR]; th=[col[n] for n in TH]
    out={'flex_mae':float(e[np.ix_(rows,fl)].mean())}
    sm=rows[:,None] & ~spread_missing[:,sp]
    out['spread_mae']=float(e[:,sp][sm].mean())
    out['thumb_mae']=float(e[np.ix_(rows,th)].mean())
    allm=np.ones_like(e,bool); allm[:,sp]=~spread_missing[:,sp]
    mm=rows[:,None]&allm
    out['all_mae']=float(e[mm].mean()); out['all_rmse']=float(np.sqrt((e[mm]**2).mean()))
    out['per_joint_mae']={OUT[j]:float(e[rows,j].mean()) for j in range(len(OUT)) if OUT[j] not in SPR}
    return out

cm,C,U=fit_controls(tr)
pf=PolynomialFeatures(2, include_bias=True)
dec=Ridge(alpha=1.0).fit(pf.fit_transform(U[tr]), Xf[tr])
pred=dec.predict(pf.transform(U))
ev={'quadratic_12ctrl_holdout':errors(pred,Xf,tm)}
# baseline: predict each held-out hand by the training-set mean pose
mean_pred=np.tile(Xf[tr].mean(0),(len(Xf),1))
ev['train_mean_baseline_holdout']=errors(mean_pred,Xf,tm)
# baseline: nearest category median? skip
# cross-validation by video (leave-one-video-out) for stability
cv={}
for v in sorted(set(videos)):
    te_v=videos==v
    rows=np.where(~te_v)[0]
    cmv,Cv,Uv=fit_controls(rows)
    d=Ridge(alpha=1.0).fit(pf.fit_transform(Uv[rows]), Xf[rows])
    pv=d.predict(pf.transform(Uv))
    cv[v]=errors(pv,Xf,te_v)['flex_mae']
ev['leave_one_video_out_flex_mae']=cv
ev['leave_one_video_out_flex_mae_mean']=float(np.mean(list(cv.values())))
print(json.dumps({k:(v if not isinstance(v,dict) else {a:(round(b,2) if isinstance(b,float) else b) for a,b in v.items() if a!='per_joint_mae'}) for k,v in ev.items()}, indent=1))
percat={}
for c in sorted(set(cats[tm])):
    m=tm&(cats==c); percat[c]=dict(n=int(m.sum()), **{k:round(v,2) for k,v in errors(pred,Xf,m).items() if k!='per_joint_mae'})
print(percat)
print('curl PCA explained var', {f:round(cm[f]['evr'],3) for f in FG})

# ---------- clustering ----------
Z=(Xf-Xf.mean(0))/(Xf.std(0)+1e-9)
km=KMeans(10, n_init=10, random_state=0).fit(Z)
clusters=[]
for k in range(10):
    m=km.labels_==k
    clusters.append(dict(cluster=k, n=int(m.sum()), categories=dict(collections.Counter(cats[m]).most_common(4)),
        median={n:round(float(np.median(Xf[m,col[n]])),1) for n in OUT}, mean_curl=round(float(C[m].mean()),3)))
clusters.sort(key=lambda c:c['mean_curl'])
for c in clusters: print(c['cluster'], c['n'], c['mean_curl'], c['categories'], [c['median'][n] for n in FLEX])

# ---------- limits ----------
limits={n:[round(float(np.percentile(Xf[:,col[n]],0.5)),1), round(float(np.percentile(Xf[:,col[n]],99.5)),1)] for n in OUT}

# ---------- exemplar poses from data ----------
cm_mean=C.mean(1)
def pick_knn_median(mask, target_ctrl, k=60, extra_cost=None):
    ids=np.where(mask)[0]
    if len(ids)==0: return None
    d=np.linalg.norm(C[ids]-target_ctrl,axis=1)
    sel=ids[np.argsort(d)[:min(k,len(ids))]]
    return sel
exemplars={}
def summarize(sel):
    return {n:round(float(np.median(Xf[sel,col[n]])),1) for n in OUT}, dict(collections.Counter(cats[sel])), len(sel)

# relaxed: mean curl around 0.25 (slightly bent, natural rest)
sel=pick_knn_median(np.ones(len(C),bool), np.full(4,0.25), 150)
exemplars['relaxed']=summarize(sel)
# open palm: straightest 8% with fingers spread (spread index positive-ish)
thr=np.percentile(cm_mean,8)
sel=np.where(cm_mean<=thr)[0]
exemplars['open_palm']=summarize(sel)
# typing
sel=np.where(cats=='typing')[0]
exemplars['typing']=summarize(sel)
# phone
sel=np.where(cats=='phone')[0]
exemplars['phone']=summarize(sel)
# fist: most curled 3%
thr=np.percentile(cm_mean,97)
sel=np.where(cm_mean>=thr)[0]
exemplars['fist']=summarize(sel)
# wave
sel=np.where(cats=='wave')[0]
exemplars['wave']=summarize(sel)
for k,(med,cc,n) in exemplars.items():
    print(k, n, cc, [med[n_] for n_ in FLEX], 'spr', [med[n_] for n_ in SPR], 'th', [med[n_] for n_ in TH])

# decode exemplars through model: controls from exemplar median -> decoded pose (lies on learned manifold)
decoded={}
for k,(med,cc,n) in exemplars.items():
    x=np.array([med[n_] for n_ in OUT])
    c=[]
    for f in FG:
        cols=[col[f'{f}_{j}'] for j in ['mcp_flex','pip_flex','dip_flex']]
        s=(x[cols]-np.array(cm[f]['mean']))@np.array(cm[f]['comp'])
        c.append(np.clip((s-cm[f]['lo'])/(cm[f]['hi']-cm[f]['lo']),-0.15,1.15))
    u=np.concatenate([c, x[[col[s] for s in SPR]], x[[col[t] for t in TH]]])
    y=dec.predict(pf.transform(u[None]))[0]
    decoded[k]=dict(controls={n_:round(float(v),3) for n_,v in zip([f'{f}_curl' for f in FG]+SPR+TH,u)},
                    pose={n_:round(float(v),1) for n_,v in zip(OUT,y)},
                    exemplar={n_:round(float(v),1) for n_,v in zip(OUT,x)})
    print(' decoded',k,[round(float(v),1) for v in y[:12]])

model=dict(
  description='Quadratic decoder: 12 controls (4 per-finger curl scores from PCA of MCP/PIP/DIP, 4 spreads, 4 thumb angles) -> 20 joint angles (deg).',
  OUT=OUT, controls=[f'{f}_curl' for f in FG]+SPR+TH, curl_models=cm,
  poly_powers=pf.powers_.tolist(), coef=dec.coef_.tolist(), intercept=dec.intercept_.tolist(),
  limits=limits, clusters=clusters, exemplars={k:dict(median=v[0], categories={str(a):int(b) for a,b in v[1].items()}, n=v[2]) for k,v in exemplars.items()},
  decoded=decoded, evaluation=ev, per_category_holdout=percat, test_videos=TEST_VIDEOS,
  n_train=int(len(tr)), n_test=int(tm.sum()))
json.dump(model, open('hand_pose_model.json','w'), indent=1)
np.savez('model_arrays.npz', Xf=Xf, U=U, C=C, is_test=is_test, spread_missing=spread_missing, pred=pred, labels=km.labels_)
