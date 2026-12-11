import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
V=['old','p1','p2']; lab={'old':'old (--old-loco)','p1':'pass 1','p2':'pass 2'}; cols={'old':'#c0504d','p1':'#e0a030','p2':'#2e7d32'}
D={v:json.load(open(f'/tmp/sf2/loco_{v}.json')) for v in V}
phs=['walk_full','jog','sprint','skid','flick_back_turn','hard_reverse','jog_curve','walk_curve']
def slide(d):
    tr=d['trace']; t=np.array([r[0] for r in tr]); ph=[r[3] for r in tr]; F=np.array([r[5] for r in tr])[:,2:4,:]
    g=[np.median([F[i,k,1] for i in range(len(tr)) if ph[i]=='idle']) for k in range(2)]
    o={}
    for p in phs:
        vs=[np.hypot(*((F[i,k,[0,2]]-F[i-1,k,[0,2]])/(t[i]-t[i-1]))) for i in range(1,len(tr)) if ph[i]==p and ph[i-1]==p for k in range(2) if F[i,k,1]<g[k]+0.015 and F[i-1,k,1]<g[k]+0.015]
        o[p]=(float(np.median(vs)*100) if vs else 0, float(np.percentile(vs,75)*100) if vs else 0)
    return o
S={v:slide(d) for v,d in D.items()}; json.dump(S,open('/tmp/sf2/slide_summary_p2.json','w'),indent=1)
fig,ax=plt.subplots(3,1,figsize=(14,11),gridspec_kw={'height_ratios':[3,2,2]})
for v in V:
    tr=D[v]['trace']; ax[0].plot([r[0] for r in tr],[r[1] for r in tr],color=cols[v],lw=1.4,label=lab[v])
last=None
for r in D['p2']['trace']:
    if r[3]!=last: ax[0].axvline(r[0],color='#999',lw=0.5); ax[0].text(r[0]+0.05,5.6,r[3],rotation=90,fontsize=7,va='top',color='#555'); last=r[3]
ax[0].set_ylabel('ground speed m/s'); ax[0].set_ylim(0,5.8); ax[0].legend(loc='upper left'); ax[0].set_title('White Hat, Black Tricks - scripted input test, Jules (pass 2: tree start/stop/turn, reversal plant)')
x=np.arange(len(phs)); w=0.27
for j,v in enumerate(V):
    ax[1].bar(x+(j-1)*w,[S[v][p][0] for p in phs],w,color=cols[v],label=lab[v]+' median')
    for xx,p in zip(x+(j-1)*w,phs): ax[1].text(xx,S[v][p][0]+2,f'{S[v][p][0]:.0f}',ha='center',fontsize=7)
ax[1].set_xticks(x); ax[1].set_xticklabels(phs,fontsize=8); ax[1].set_ylabel('planted-foot slide cm/s (median)'); ax[1].legend(fontsize=8)
g=['walk_full','jog','sprint']
ax[2].set_title('camera smoothness at 144 Hz: per-frame travel CV (0 = smooth)',fontsize=9)
for j,v in enumerate(V):
    vals=[D[v]['camera'][p]['cam_step_cv'] for p in g]
    ax[2].bar(np.arange(3)+(j-1)*w,vals,w,color=cols[v],label=lab[v])
    for xx,vv in zip(np.arange(3)+(j-1)*w,vals): ax[2].text(xx,vv+0.02,f'{vv:.3f}',ha='center',fontsize=8)
ax[2].set_xticks(range(3)); ax[2].set_xticklabels(g); ax[2].legend(fontsize=8)
plt.tight_layout(); plt.savefig('/workspace/college-hacker-game/studio/handoff/gamer-grok/skin_mesh_movement_fix/previews/p2_movement_graph.png',dpi=90)
for p in phs: print(p, [round(S[v][p][0],1) for v in V])
