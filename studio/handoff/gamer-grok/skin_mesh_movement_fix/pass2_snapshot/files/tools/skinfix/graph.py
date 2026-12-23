import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D={v:json.load(open(f'/tmp/sf/loco_{v}.json')) for v in ['before','after']}
fig,ax=plt.subplots(3,1,figsize=(14,11),gridspec_kw={'height_ratios':[3,2,2]})
cols={'before':'#c0504d','after':'#2e7d32'}
for v,d in D.items():
    tr=d['trace']; t=[r[0] for r in tr]; s=[r[1] for r in tr]
    ax[0].plot(t,s,color=cols[v],lw=1.6,label=v+(' (--old-loco)' if v=='before' else ' (loco v2)'))
tr=D['after']['trace']; last=None
for i,r in enumerate(tr):
    if r[3]!=last:
        ax[0].axvline(r[0],color='#999',lw=0.5); ax[0].text(r[0]+0.05,5.6,r[3],rotation=90,fontsize=7,va='top',color='#555'); last=r[3]
for y,l in [(1.5,'walk 1.5'),(3.3,'jog 3.3'),(5.2,'sprint 5.2')]: ax[0].axhline(y,ls=':',color='#888',lw=0.8); ax[0].text(26.6,y,l,fontsize=8,va='center')
ax[0].set_ylabel('ground speed m/s'); ax[0].set_xlim(0,27.5); ax[0].set_ylim(0,5.8); ax[0].legend(loc='upper left'); ax[0].set_title('White Hat, Black Tricks - scripted input test (Jules, 144 Hz render / 60 Hz physics)')
# slide per phase
phs=['walk_full','walk_half_tilt','stop_walk','jog','sprint','jog_curve','walk_curve','hard_reverse']
def slide(d):
    tr=d['trace']; t=np.array([r[0] for r in tr]); ph=[r[3] for r in tr]; F=np.array([r[5] for r in tr])[:,2:4,:]
    g=[np.median([F[i,k,1] for i in range(len(tr)) if ph[i]=='idle']) for k in range(2)]
    o={}
    for p in phs:
        vs=[np.hypot(*((F[i,k,[0,2]]-F[i-1,k,[0,2]])/(t[i]-t[i-1]))) for i in range(1,len(tr)) if ph[i]==p and ph[i-1]==p for k in range(2) if F[i,k,1]<g[k]+0.015 and F[i-1,k,1]<g[k]+0.015]
        o[p]=(np.median(vs)*100 if vs else 0, np.percentile(vs,75)*100 if vs else 0)
    return o
S={v:slide(d) for v,d in D.items()}
json.dump(S,open('/tmp/sf/slide_summary.json','w'),indent=1)
x=np.arange(len(phs))
for j,v in enumerate(['before','after']):
    ax[1].bar(x+(j-0.5)*0.38,[S[v][p][0] for p in phs],0.38,color=cols[v],label=v+' median')
    ax[1].scatter(x+(j-0.5)*0.38,[S[v][p][1] for p in phs],color='k',s=10,zorder=3)
ax[1].set_xticks(x); ax[1].set_xticklabels(phs,fontsize=8); ax[1].set_ylabel('planted-foot slide cm/s\n(bar median, dot p75)'); ax[1].legend()
# camera per-frame travel
for v,d in D.items():
    c=d['camera']
ax[2].set_title('camera smoothness at 144 Hz: per-frame camera travel, coefficient of variation (0 = perfectly smooth)',fontsize=9)
g=['walk_full','jog','sprint']
for j,v in enumerate(['before','after']):
    vals=[D[v]['camera'][p]['cam_step_cv'] for p in g]
    b=ax[2].bar(np.arange(3)+(j-0.5)*0.38,vals,0.38,color=cols[v],label=v)
    for xx,vv in zip(np.arange(3)+(j-0.5)*0.38,vals): ax[2].text(xx,vv+0.02,f'{vv:.3f}',ha='center',fontsize=8)
ax[2].set_xticks(range(3)); ax[2].set_xticklabels(g); ax[2].legend()
plt.tight_layout(); plt.savefig('/workspace/college-hacker-game/studio/handoff/gamer-grok/skin_mesh_movement_fix/previews/movement_graph_before_after.png',dpi=90)
print(S)
