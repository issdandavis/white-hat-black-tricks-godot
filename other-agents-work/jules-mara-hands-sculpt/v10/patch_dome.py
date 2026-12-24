s=open('sculpt_v10.py').read()
if 'dome_h' not in s:
    s=s.replace("    ts=E('ts', 0.945),", """    dome_h=E('dome_h', 0.0),   # tip dome height as fraction of tip half-thickness
    dome_q=E('dome_q', 2.0),   # dome profile exponent over radial fraction
    ts=E('ts', 0.945),""")
marker="print('MAXDISP mm', round(maxd*1000,2))\n"
add='''if P['dome_h']>0:
    # normals of the displaced mesh (for cap detection)
    for i in range(N): me.vertices[i].co=NEW[i]
    me.update()
    VN=np.array([tuple(v.normal) for v in me.vertices])
    dm_max=0
    for side in 'lr':
        HF=HandFrame(arm,side); sgn=1.0 if side=='l' else -1.0
        side_groups=[g for g in groups if CO[g[0]][0]*sgn>0]
        side_idx=[g[0] for g in side_groups]
        for f in FINGERS:
            ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
            members=[i for i in side_idx if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
            def loc2(i):
                p=NEW[i]; s_,c_,d_,_=closest_on_polyline(p,ch)
                if s_>=total-1e-9: s_=total+(p-ch[3]).dot(dl); c_=ch[3]+dl*(s_-total); d_=dl
                return s_, c_, d_
            tip_s=max(loc2(i)[0] for i in members)
            rr=[]
            for i in members:
                s_,c_,d_=loc2(i)
                if 0.86<=s_/tip_s<=0.92: rr.append(np.linalg.norm((NEW[i]-c_)-d_*(NEW[i]-c_).dot(d_)))
            R=float(np.mean(rr))
            cnt=0
            for g in side_groups:
                i=g[0]
                wfi=sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))
                if wfi<0.5: continue
                s_,c_,d_=loc2(i); t=s_/tip_s
                if t<0.90: continue
                na=float(np.mean([VN[k] for k in g],axis=0).dot(d_))
                cap=ss(0.30,0.70,na)*ss(0.92,0.955,t)
                if cap<=0: continue
                rv=NEW[i]-c_; rad=np.linalg.norm(rv-d_*rv.dot(d_))
                rho=min(1.0, rad/R)
                h=P['dome_h']*R*max(0.0,1-rho**P['dome_q'])*cap
                for k in g: NEW[k]=NEW[k]+d_*h
                dm_max=max(dm_max,h); cnt+=1
            print('DOME', side, f, 'R mm %.2f'%(R*1000), 'verts', cnt)
    print('DOME max mm', round(dm_max*1000,2))
'''
assert marker in s
s=s.replace(marker, marker+add,1)
open('sculpt_v10.py','w').write(s)
print('patched')
