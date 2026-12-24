import sys, json, math, copy, itertools
import numpy as np
src=open('v11p2/phone_place_twist.py').read()
A_=sys.argv[sys.argv.index('--')+1:]
cfg_path=A_[4]
base_cfg=json.load(open(cfg_path))
mode=A_[6] if len(A_)>6 else 'yaw'
def runall(cfg,label):
    head=src.split("box((12, 12, 0.08)")[0]
    json.dump(cfg,open('/tmp/phsweep_cfg.json','w'))
    g=dict(globals()); g['A_']=list(A_); g['A_'][4]='/tmp/phsweep_cfg.json'
    head=head.replace("args = sys.argv[sys.argv.index('--')+1:]","args = A_")
    exec(head, g)
    center=g['center']; x=g['x']; up=g['up']; n=g['n']; P=g['P']; arm=g['arm']; body=g['body']; vg=g['vg']; side='r'
    Wd=g['Wd']; L=g['L']; T=g['T']
    def loc(p):
        d=np.asarray(p)-center; return np.array([d@x, d@up, d@n])*1000
    print('PHONE center',np.round(center,4),'x',np.round(x,3),'up',np.round(up,3),'n',np.round(n,3),'L W T mm',L*1000,Wd*1000,T*1000)
    for f in ('index','middle','ring','pinky','thumb'):
        pts=[np.array(arm.matrix_world@arm.pose.bones['%s_0%d_%s'%(f,j,side)].head) for j in (1,2,3)]+[np.array(arm.matrix_world@arm.pose.bones['%s_03_%s'%(f,side)].tail)]
        L3=[loc(p) for p in pts]
        segs=[]
        for j in range(3):
            d=pts[j+1]-pts[j]; d/=np.linalg.norm(d); segs.append('%.2f,%.2f,%.2f'%(d@x,d@up,d@n))
        ids={jj:[v.index for v in body.data.vertices if sum(gg.weight for gg in v.groups if vg.get(gg.group,'')=='%s_0%d_r'%(f,jj))>0.5] for jj in (1,2,3)}
        ext=[]
        for jj in (1,2,3):
            if ids[jj]:
                S=np.array([loc(P[i]) for i in ids[jj]])
                ext.append('j%d x[%.0f,%.0f] up[%.0f,%.0f] n[%.0f,%.0f]'%(jj,S[:,0].min(),S[:,0].max(),S[:,1].min(),S[:,1].max(),S[:,2].min(),S[:,2].max()))
        print('%-6s '%f+' | '.join('(%s)'%' '.join('%4.0f'%q for q in l) for l in L3),' seg dirs',segs)
        print('       ',' ; '.join(ext))
def run(cfg, label):
    head=src.split("box((12, 12, 0.08)")[0]
    json.dump(cfg,open('/tmp/phsweep_cfg.json','w'))
    g=dict(globals()); g['A_']=list(A_); g['A_'][4]='/tmp/phsweep_cfg.json'
    head=head.replace("args = sys.argv[sys.argv.index('--')+1:]","args = A_")
    exec(head, g)
    center=g['center']; x=g['x']; up=g['up']; n=g['n']; P=g['P']; arm=g['arm']; body=g['body']; vg=g['vg']; side='r'
    Wd=g['Wd']; L=g['L']; T=g['T']
    def loc(p):
        d=np.asarray(p)-center; return np.array([d@x, d@up, d@n])*1000
    cd=np.array([0.12,-0.25,0.55]); cd=cd/np.linalg.norm(cd)
    out=[]
    for f in ('index','ring','pinky'):
        pts=[np.array(arm.matrix_world@arm.pose.bones['%s_0%d_%s'%(f,j,side)].head) for j in (1,2,3)]+[np.array(arm.matrix_world@arm.pose.bones['%s_03_%s'%(f,side)].tail)]
        L3=[loc(p) for p in pts]
        dseg=pts[3]-pts[2]; dseg=dseg/np.linalg.norm(dseg)
        dl=np.array([dseg@x,dseg@up,dseg@n]); ang=0
        ids=[v.index for v in body.data.vertices if sum(gg.weight for gg in v.groups if vg.get(gg.group,'').startswith(f) and vg.get(gg.group,'').endswith('_r'))>0.5]
        S=np.array([loc(P[i]) for i in ids])
        sgn=1 if L3[0][0]>0 else -1
        beside=S[(sgn*S[:,0]>Wd/2*1000-2)&(np.abs(S[:,2])<6)]
        over=S[(sgn*S[:,0]<Wd/2*1000-3)&(S[:,2]>T/2*1000-1)]
        out.append('%s mcp(%s) pip(%s) dip(%s) tip(%s) dir(x,up,n) %.2f %.2f %.2f beside %d over %d nmax %.1f'%(f,' '.join('%.0f'%q for q in L3[0]),' '.join('%.0f'%q for q in L3[1]),' '.join('%.0f'%q for q in L3[2]),' '.join('%.0f'%q for q in L3[3]),*dl,len(beside),len(over),S[:,2].max()))
    print('PS',label,'||',' || '.join(out))
def rot_about(v, axis, deg):
    a=axis/np.linalg.norm(axis); t=math.radians(deg)
    return v*math.cos(t)+np.cross(a,v)*math.sin(t)+a*np.dot(a,v)*(1-math.cos(t))
if mode=='yaw':
    for yaw in (-40,-30,-20,-10,0,10,20,30,40):
        cfg=copy.deepcopy(base_cfg)
        a=cfg['arms']['r']
        fwd=np.array(a['fwd'],float); palm=np.array(a['palm'],float)
        a['fwd']=rot_about(fwd,palm,yaw).tolist()
        run(cfg,'yaw%d'%yaw)

if mode=='phoneup':
    for yaw in (-60,-45,-30,-15,0,15,30,45,60):
      for slide in (0.045,0.065,0.085):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        cfg.setdefault('phone',{})['up']=rot_about(up0,palm,yaw).tolist()
        cfg['phone']['slide']=slide
        run(cfg,'yaw%d_sl%.3f'%(yaw,slide))

if mode=='curl':
    for pip in (20,30,40,50,60):
      for dip in (40,55,70,85,100):
        for sp in (0,15,30):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']
            fg['curls']['index']=[-14,pip,dip]; fg['curls']['ring']=[-14,pip,dip-5]; fg['curls']['pinky']=[-14,pip,dip-10]
            fg['spread']={'index':-sp,'ring':sp,'pinky':sp}
            run(cfg,'pip%d_dip%d_sp%d'%(pip,dip,sp))

if mode=='yaw2':
    for yaw in (60,75,90,105,120,-75,-90,-105,-120):
      for slide in (0.02,0.04,0.065):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        cfg.setdefault('phone',{})['up']=rot_about(up0,palm,yaw).tolist()
        cfg['phone']['slide']=slide
        run(cfg,'yaw%d_sl%.3f'%(yaw,slide))

unit=lambda v: v/np.linalg.norm(v)
if mode=="yaw3":
    for yaw in (75,90,105):
      for slide in (0.0,0.02,0.04):
        for off in (-0.03,-0.015,0,0.015,0.03):
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            u=rot_about(up0,palm,yaw); cfg.setdefault('phone',{})['up']=u.tolist()
            n=unit(palm - u*np.dot(palm,u)); xx=np.cross(u,n)
            cfg['phone']['slide']=slide
            cfg['phone']['offset']=(xx*off).tolist()
            run(cfg,'yaw%d_sl%.2f_off%+.3f'%(yaw,slide,off))

if mode=='spread':
    for spi in (-20,-40,-60,-80):
      for spo in (0,20,40,60):
        for dip in (70,90,110):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']
            fg['curls']['index']=[-14,40,dip]; fg['curls']['ring']=[-14,40,dip-5]; fg['curls']['pinky']=[-14,40,dip-10]
            fg['spread']={'index':spi,'ring':spo,'pinky':spo}
            run(cfg,'spi%d_spo%d_dip%d'%(spi,spo,dip))

if mode=='spread2':
    for spi in (-60,-80,-100):
      for spo in (20,40,60):
       for spp in (20,40,60,80):
        for di,dr,dp in ((110,95,90),(100,90,85),(120,100,95),(110,100,100)):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']
            fg['curls']['index']=[-14,40,di]; fg['curls']['ring']=[-14,40,dr]; fg['curls']['pinky']=[-14,40,dp]
            fg['spread']={'index':spi,'ring':spo,'pinky':spp}
            run(cfg,'spi%d_spo%d_spp%d_d%d/%d/%d'%(spi,spo,spp,di,dr,dp))

if mode=='spread3':
    for spo in (25,35,45,55):
      for spp in (10,20,30,40):
       for pr in (30,40,50):
        for dr,dp in ((85,80),(90,85),(95,90),(100,95)):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']
            fg['curls']['index']=[-14,40,110]; fg['curls']['ring']=[-14,pr,dr]; fg['curls']['pinky']=[-14,pr,dp]
            fg['spread']={'index':-60,'ring':spo,'pinky':spp}
            run(cfg,'spo%d_spp%d_pr%d_d%d/%d'%(spo,spp,pr,dr,dp))

if mode=='diag':
    runall(base_cfg,'diag')

if mode=='along':
    for mi in (-14,0,15,30):
      for mo in (-14,0,15,30):
        for spi,spo in ((0,0),(-20,20),(-35,35)):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']
            fg['curls']['index']=[mi,10,10]; fg['curls']['ring']=[mo,10,10]; fg['curls']['pinky']=[mo,10,10]
            fg['spread']={'index':spi,'ring':spo,'pinky':spo}
            run(cfg,'mi%d_mo%d_sp%d'%(mi,mo,spi))

if mode=='y0':
    for sl in (0.065,0.072,0.08):
      for mc in ((-14,-30),(-4,-20),(6,-10)):
        for pm in ((-14,20,-30),(0,30,10),(10,35,15)):
         for pk in (0,-10,-20):
            cfg=copy.deepcopy(base_cfg)
            cfg['phone']['slide']=sl
            fg=cfg['arms']['r']['fingers']
            fg['curls']['index']=[-14,10,10]; fg['curls']['ring']=[-14,10,10]; fg['curls']['pinky']=[-14,10,10]
            fg['curls']['middle']=list(pm)
            fg['spread']={'pinky':pk}
            run(cfg,'sl%.3f_mc%s_pm%s_pk%d'%(sl,mc,pm,pk))

if mode=='z0':
    for yaw in (60,75,90,105,120):
      for slide in (-0.02,0.0,0.02,0.04):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=axis=palm/np.linalg.norm(palm); tt=math.radians(yaw)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=slide
        print('== yaw',yaw,'slide',slide); runall(cfg,'z')
def extrep(cfg,label):
    head=src.split("box((12, 12, 0.08)")[0]
    json.dump(cfg,open('/tmp/phsweep_cfg.json','w'))
    g=dict(globals()); g['A_']=list(A_); g['A_'][4]='/tmp/phsweep_cfg.json'
    head=head.replace("args = sys.argv[sys.argv.index('--')+1:]","args = A_")
    exec(head, g)
    center=g['center']; x=g['x']; up=g['up']; n=g['n']; P=g['P']; arm=g['arm']; body=g['body']; vg=g['vg']
    Wd=g['Wd']*1000; L=g['L']*1000; T=g['T']*1000
    def loc(p):
        d=np.asarray(p)-center; return np.array([d@x, d@up, d@n])*1000
    out=[]
    for f in ('index','middle','ring','pinky','thumb'):
        pts=[loc(np.array(arm.matrix_world@arm.pose.bones['%s_0%d_r'%(f,j)].head)) for j in (1,2,3)]+[loc(np.array(arm.matrix_world@arm.pose.bones['%s_03_r'%f].tail))]
        ids=[v.index for v in body.data.vertices if sum(gg.weight for gg in v.groups if vg.get(gg.group,'').startswith(f) and vg.get(gg.group,'').endswith('_r'))>0.3]
        S=np.array([loc(P[i]) for i in ids])
        ox=S[(np.abs(S[:,0])>Wd/2+8)]; ou=S[(np.abs(S[:,1])>L/2+8)]
        above=S[S[:,2]>T/2+1]
        out.append('%s mcp(%s) tip(%s) x[%.0f,%.0f] up[%.0f,%.0f] n[%.0f,%.0f] outX %d outUp %d aboveScreen %d'%(f[:3],' '.join('%.0f'%q for q in pts[0]),' '.join('%.0f'%q for q in pts[3]),S[:,0].min(),S[:,0].max(),S[:,1].min(),S[:,1].max(),S[:,2].min(),S[:,2].max(),len(ox),len(ou),len(above)))
    print('EX',label,'\n   '+'\n   '.join(out))
if mode=='z1':
    for yaw in (90,):
      for ox in (-0.03,-0.02,-0.01,0.0):
       for ou in (-0.005,0.01):
        for cu in ((-14,25,25),(-14,40,40),(-14,50,55)):
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            a=palm/np.linalg.norm(palm); tt=math.radians(yaw)
            u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
            u=u/np.linalg.norm(u)
            nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
            cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=0.0
            cfg['phone']['offset']=(xx*ox+u*ou).tolist()
            fg=cfg['arms']['r']['fingers']; fg['spread']={}
            for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
            extrep(cfg,'yaw%d ox%.3f ou%.3f cu%s'%(yaw,ox,ou,cu))
if mode=='z2':
    for yaw in (-90,):
      for ox in (-0.02,0.0,0.02):
       for ou in (-0.005,0.01):
        for cu in ((-14,25,25),(-14,40,40),(-14,50,55)):
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            a=palm/np.linalg.norm(palm); tt=math.radians(yaw)
            u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
            u=u/np.linalg.norm(u)
            nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
            cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=0.0
            cfg['phone']['offset']=(xx*ox+u*ou).tolist()
            fg=cfg['arms']['r']['fingers']; fg['spread']={}
            for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
            extrep(cfg,'yaw%d ox%.3f ou%.3f cu%s'%(yaw,ox,ou,cu))
if mode=='z3':
    for yaw in (-90,):
      for ox in (-0.08,-0.065,-0.05):
       for ou in (0.0,):
        for cu in ((-14,10,10),(-14,25,25),(-14,40,40),(0,50,60)):
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            a=palm/np.linalg.norm(palm); tt=math.radians(yaw)
            u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
            u=u/np.linalg.norm(u)
            nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
            cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=0.0
            cfg['phone']['offset']=(xx*ox+u*ou).tolist()
            fg=cfg['arms']['r']['fingers']; fg['spread']={}
            for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
            extrep(cfg,'yaw%d ox%.3f ou%.3f cu%s'%(yaw,ox,ou,cu))
if mode in ('z4','z5'):
    grid = []
    if mode=='z4':
        for ox in (-0.08,):
          for ad in (8,0,-6):
            for mid in ((-14,20,-30),(-14,35,20),(-14,45,35),(-5,50,45)):
              for ou in (0.0,):
                grid.append((ox,ad,mid,ou,None))
    for ox,ad,mid,ou,th in grid:
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            a=palm/np.linalg.norm(palm); tt=math.radians(-90)
            u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
            u=u/np.linalg.norm(u)
            nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
            cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=0.0
            cfg['phone']['offset']=(xx*ox+u*ou).tolist()
            fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=ad
            for f in ('index','ring','pinky'): fg['curls'][f]=[-14,10,10]
            fg['curls']['middle']=list(mid)
            extrep(cfg,'ox%.3f ad%d mid%s'%(ox,ad,mid))
def extrep2(cfg,label):
    head=src.split("box((12, 12, 0.08)")[0]
    json.dump(cfg,open('/tmp/phsweep_cfg.json','w'))
    g=dict(globals()); g['A_']=list(A_); g['A_'][4]='/tmp/phsweep_cfg.json'
    head=head.replace("args = sys.argv[sys.argv.index('--')+1:]","args = A_")
    exec(head, g)
    center=g['center']; x=g['x']; up=g['up']; n=g['n']; P=g['P']; arm=g['arm']; body=g['body']; vg=g['vg']
    Wd=g['Wd']*1000; L=g['L']*1000; T=g['T']*1000
    def loc(p):
        d=np.asarray(p)-center; return np.array([d@x, d@up, d@n])*1000
    out=[]
    for f in ('index','middle','ring','pinky','thumb'):
        pts=[loc(np.array(arm.matrix_world@arm.pose.bones['%s_0%d_r'%(f,j)].head)) for j in (1,2,3)]+[loc(np.array(arm.matrix_world@arm.pose.bones['%s_03_r'%f].tail))]
        ids=[v.index for v in body.data.vertices if sum(gg.weight for gg in v.groups if vg.get(gg.group,'').startswith(f) and vg.get(gg.group,'').endswith('_r'))>0.3]
        S=np.array([loc(P[i]) for i in ids])
        ox=S[(np.abs(S[:,0])>Wd/2+8)]; ou=S[(np.abs(S[:,1])>L/2+8)]
        above=S[S[:,2]>T/2+1]
        out.append('%s J%s mcp(%s) tip(%s) x[%.0f,%.0f] up[%.0f,%.0f] n[%.0f,%.0f] outX %d outUp %d aboveScreen %d'%(f[:3],' '.join('('+' '.join('%.0f'%q for q in p)+')' for p in pts[1:3]),' '.join('%.0f'%q for q in pts[0]),' '.join('%.0f'%q for q in pts[3]),S[:,0].min(),S[:,0].max(),S[:,1].min(),S[:,1].max(),S[:,2].min(),S[:,2].max(),len(ox),len(ou),len(above)))
    print('EX',label,'\n   '+'\n   '.join(out))
if mode=='z6':
    for mid in ((-14,20,-30),(-14,30,-10),(-14,30,10),(-14,40,10),(-14,40,30)):
      for ox in (-0.08,-0.072):
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            a=palm/np.linalg.norm(palm); tt=math.radians(-90)
            u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
            u=u/np.linalg.norm(u)
            nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
            cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=0.0
            cfg['phone']['offset']=(xx*ox).tolist()
            fg=cfg['arms']['r']['fingers']; fg['spread']={}
            for f in ('index','ring','pinky'): fg['curls'][f]=[-14,10,10]
            fg['curls']['middle']=list(mid)
            extrep2(cfg,'ox%.3f mid%s'%(ox,mid))

if mode=='z7':
    for tw in (0,30,60,90,-30,-60,-90):
      for cu in ((-14,30,20),(-14,45,35),(0,50,50)):
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            a=palm/np.linalg.norm(palm); tt=math.radians(-90)
            u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
            u=u/np.linalg.norm(u)
            nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
            cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=0.0
            cfg['phone']['offset']=(xx*-0.08).tolist()
            fg=cfg['arms']['r']['fingers']; fg['spread']={}
            for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
            fg['twist']={f:tw for f in ('index','middle','ring','pinky')}
            extrep2(cfg,'tw%d cu%s'%(tw,cu))
if mode=='z8':
    for spi,spp in ((0,0),(-15,15),(-25,25),(-35,35)):
      for cu in ((-14,10,10),(-14,30,30),(-14,45,45),(-14,60,60),(0,60,70)):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']
            for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
            fg['spread']={'index':spi,'pinky':spp}
            extrep2(cfg,'sp%d/%d cu%s'%(spi,spp,cu))
if mode=='z9':
    for tw in (40,50,60,70):
      for dip in (-30,-10,10,30):
       for ox in (-0.08,-0.075):
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            a=palm/np.linalg.norm(palm); tt=math.radians(-90)
            u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
            u=u/np.linalg.norm(u)
            nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
            cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=0.0
            cfg['phone']['offset']=(xx*ox).tolist()
            fg=cfg['arms']['r']['fingers']; fg['spread']={}
            for f in ('index','ring','pinky'): fg['curls'][f]=[-14,10,10]
            fg['curls']['middle']=[-14,20,dip]
            fg['twist']={'middle':tw}; fg['twist_joints']=[2,3]
            extrep2(cfg,'tw%d dip%d ox%.3f'%(tw,dip,ox))
if mode=='z10':
    for tw in (30,45,60,-30,-45,-60):
      for cu in ((-14,20,-30),(-14,30,0),(-14,40,20),(-14,50,40)):
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            a=palm/np.linalg.norm(palm); tt=math.radians(-90)
            u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
            u=u/np.linalg.norm(u)
            nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
            cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=0.0
            cfg['phone']['offset']=(xx*-0.08).tolist()
            fg=cfg['arms']['r']['fingers']; fg['spread']={}
            for f in ('index','ring','pinky'): fg['curls'][f]=[-14,10,10]
            fg['curls']['middle']=list(cu)
            fg['twist']={'middle':tw}; fg['twist_joints']=[1,2,3]
            extrep2(cfg,'tw%d cu%s'%(tw,cu))
if mode=='z11':
    for th in ((20,0,0,32),(20,0,0,0),(20,0,0,-30),(20,0,0,60),(40,10,10,32),(0,0,0,32),(-20,0,0,32)):
            cfg=copy.deepcopy(base_cfg)
            up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
            a=palm/np.linalg.norm(palm); tt=math.radians(-90)
            u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
            u=u/np.linalg.norm(u)
            nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
            cfg.setdefault('phone',{})['up']=u.tolist(); cfg['phone']['slide']=0.0
            cfg['phone']['offset']=(xx*-0.08).tolist()
            fg=cfg['arms']['r']['fingers']; fg['spread']={}
            for f in ('index','ring','pinky'): fg['curls'][f]=[-14,10,10]
            fg['curls']['middle']=[-14,50,40]; fg['twist']={'middle':60}; fg['twist_joints']=[1,2,3]
            fg['thumb']=list(th)
            extrep2(cfg,'th%s'%(th,))
if mode=='z12':
    for ad in (8,0,-8,-16):
      for cu in ((-14,10,10),(-14,25,25),(-14,35,35)):
       for tw in (0,45,-45):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=ad
            for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
            if tw: fg['twist']={f:tw for f in ('index','middle','ring','pinky')}
            extrep2(cfg,'ad%d cu%s tw%d'%(ad,cu,tw))
if mode=='z13':
    for ad in (14,20,26):
      for ci,cm,cr,cp in (((-14,10,10),)*4, ((-14,20,15),(-14,25,20),(-14,25,20),(-14,20,15)), ((-14,30,25),(-14,35,30),(-14,35,30),(-14,30,25))):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=ad
            for f,cu in zip(('index','middle','ring','pinky'),(ci,cm,cr,cp)): fg['curls'][f]=list(cu)
            extrep2(cfg,'ad%d %s'%(ad,(ci,cm)))
if mode=='z14':
    for ad in (26,32,38):
      for pin in (-14,-6,2,10):
       for idx in (-14,-6,2):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=ad
            fg['curls']['index']=[idx,10,10]; fg['curls']['middle']=[-14,12,8]; fg['curls']['ring']=[-14,12,8]; fg['curls']['pinky']=[pin,10,10]
            extrep2(cfg,'ad%d idx%d pin%d'%(ad,idx,pin))
if mode=='base':
    extrep2(copy.deepcopy(base_cfg),'base')
if mode=='z16':
    for ad in (8,14,20,26,32):
      for sp in (True,False):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']; fg['adduct']=ad
            if not sp: fg['spread']={}
            extrep2(cfg,'ad%d sp%s'%(ad,sp))
if mode=='z17':
    for tw in (15,25,35,-15,-25):
      for pip in (10,18,26):
            cfg=copy.deepcopy(base_cfg)
            fg=cfg['arms']['r']['fingers']; fg['adduct']=20
            for f in ('index','ring','pinky'): fg['curls'][f]=[-14,pip,pip]
            fg['curls']['middle']=[-14,20+pip-10,-30+pip]
            fg['twist']={f:tw for f in ('index','middle','ring','pinky')}
            extrep2(cfg,'tw%d pip%d'%(tw,pip))
if mode=='b1':
    for tw in (0,30,45,60,75,90,-30,-45,-60,-75,-90):
      for cu in ((-14,10,10),(-14,25,15),(10,20,10),(25,15,10)):
        cfg=copy.deepcopy(base_cfg)
        fg=cfg['arms']['r']['fingers']
        for f in ('index','ring','pinky'): fg['curls'][f]=list(cu)
        fg['twist']={'index':tw,'pinky':-tw}; fg['twist_joints']=[1,2,3]
        extrep2(cfg,'tw%d cu%s'%(tw,cu))
if mode=='b2':
    for tw in (-20,-30,-40,-50):
      for cu in ((-14,10,10),(-14,18,12),(-14,25,15),(-5,20,10),(5,15,10)):
        cfg=copy.deepcopy(base_cfg)
        fg=cfg['arms']['r']['fingers']
        for f in ('index','ring','pinky'): fg['curls'][f]=list(cu)
        fg['twist']={'index':tw,'pinky':-tw,'ring':-tw//2}; fg['twist_joints']=[1,2,3]
        extrep2(cfg,'tw%d cu%s'%(tw,cu))
if mode=='b3':
    for tw in (-30,-40,-50):
      for ci in ((-14,18,12),(-14,25,15),(-14,30,18)):
       for slide in (0.072,0.062):
        cfg=copy.deepcopy(base_cfg)
        fg=cfg['arms']['r']['fingers']
        fg['curls']['index']=list(ci); fg['curls']['pinky']=list(ci)
        fg['twist']={'index':tw,'pinky':-tw}; fg['twist_joints']=[1,2,3]
        cfg['phone']['slide']=slide
        extrep2(cfg,'tw%d ci%s slide%.3f'%(tw,ci,slide))
if mode=='b4':
    for tw in (0,-15,-25,-35):
      for ci in ((10,8,5),(20,8,5),(30,8,5),(20,15,8),(35,12,6)):
        cfg=copy.deepcopy(base_cfg)
        fg=cfg['arms']['r']['fingers']
        fg['curls']['index']=list(ci); fg['curls']['pinky']=list(ci)
        if tw: fg['twist']={'index':tw,'pinky':-tw}; fg['twist_joints']=[1,2,3]
        extrep2(cfg,'tw%d ci%s'%(tw,ci))
if mode=='b5':
    for ox in (0.0,0.008,0.016):
     for tw in (-25,-40):
      for ci in ((-14,18,12),(-14,25,15)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        u=np.array(cfg['phone'].get('up',up0),float); u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']['offset']=(np.array(cfg['phone'].get('offset',[0,0,0]))+xx*ox).tolist()
        fg=cfg['arms']['r']['fingers']
        fg['curls']['index']=list(ci); fg['curls']['pinky']=list(ci)
        fg['twist']={'index':tw,'pinky':-tw}; fg['twist_joints']=[1,2,3]
        extrep2(cfg,'ox%.3f tw%d ci%s'%(ox,tw,ci))
if mode=='c1':
    for yaw in (90,-90):
     for ox in (-0.06,-0.04,-0.02,0.0,0.02,0.04):
      for ou in (-0.03,0.0,0.03):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(yaw)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*ox+u*ou).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=0
        for f in ('index','middle','ring','pinky'): fg['curls'][f]=[-14,10,10]
        extrep2(cfg,'yaw%d ox%.3f ou%.3f'%(yaw,ox,ou))
if mode=='c2':
    for ox in (-0.10,-0.08,-0.06,-0.04):
     for ou in (-0.015,0.0,0.015):
      for cu in ((-14,10,10),(-14,30,25),(-14,50,45),(0,60,60),(10,70,70)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(-90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*ox+u*ou).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=0
        for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
        extrep2(cfg,'ox%.3f ou%.3f cu%s'%(ox,ou,cu))
if mode=='c3':
    for ox in (-0.095,-0.085,-0.075):
     for cu in ((-14,10,10),(-14,16,14),(-14,22,18),(-14,28,22),(-6,24,18),(0,30,20)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(-90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*ox).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=0
        for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
        extrep2(cfg,'ox%.3f cu%s'%(ox,cu))
if mode=='c4':
    for ox in (0.075,0.085,0.095):
     for cu in ((-14,10,10),(-14,16,14),(-14,22,18),(-14,28,22)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*ox).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=0
        for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
        extrep2(cfg,'yaw90 ox%.3f cu%s'%(ox,cu))
if mode=='c5':
    for ox in (-0.075,-0.065,-0.055):
     for cu in ((-14,10,10),(-14,10,30),(-14,10,50),(-14,10,70),(-14,20,50),(-25,5,60),(-14,0,80)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(-90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*ox).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=0
        for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
        extrep2(cfg,'ox%.3f cu%s'%(ox,cu))
if mode=='c6':
    for ox in (-0.085,-0.08,-0.075):
     for m in ((-25,5,30),(-25,5,40),(-14,10,30),(-14,5,40)):
      for p in ((-25,5,60),(-14,10,50),(-25,5,75)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(-90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*ox).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=0
        fg['curls']['index']=[-25,5,60]; fg['curls']['ring']=[-25,5,60]
        fg['curls']['middle']=list(m); fg['curls']['pinky']=list(p)
        extrep2(cfg,'ox%.3f mid%s pin%s'%(ox,m,p))
if mode=='c7':
    for ox in (-0.085,-0.075):
     for ad in (0,15,30):
      for cu in ((-14,10,10),(-25,5,60),(-14,20,40),(-25,20,60)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(-90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*ox).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={}; fg['adduct']=ad
        for f in ('index','middle','ring','pinky'): fg['curls'][f]=list(cu)
        extrep2(cfg,'ox%.3f ad%d cu%s'%(ox,ad,cu))
    cfg=copy.deepcopy(base_cfg); extrep2(cfg,'A1REF')
if mode=='c8':
    for sp in (-60,-40,-20,0,20,40,60,80,100):
     for th in ((20,0,0,32),(20,20,20,32),(0,30,30,32),(40,10,10,32)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(-90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*-0.075).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['adduct']=0
        fg['curls']={'index':[-25,5,60],'middle':[-25,5,60],'ring':[-25,5,60],'pinky':[-25,5,60]}
        fg['spread']={'pinky':-10,'thumb':sp}
        fg['thumb']=list(th)
        extrep2(cfg,'tsp%d th%s'%(sp,th))
if mode=='c9':
    for ox in (-0.075,-0.07):
     for ou in (-0.02,0.0,0.02):
      for m in ((-25,5,60),(-25,5,75),(-25,5,90),(-35,5,80),(-25,15,80)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(-90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*ox+u*ou).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={'pinky':-10}; fg['adduct']=0
        for f in ('index','ring','pinky'): fg['curls'][f]=[-25,5,60]
        fg['curls']['middle']=list(m)
        extrep2(cfg,'ox%.3f ou%.2f mid%s'%(ox,ou,m))
if mode=='c10':
    for m in ((-25,5,60),(-25,5,90),(-25,5,110)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(-90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*-0.075).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={'pinky':-10}; fg['adduct']=0
        for f in ('index','ring','pinky'): fg['curls'][f]=[-25,5,60]
        fg['curls']['middle']=list(m)
        head=src.split("box((12, 12, 0.08)")[0]
        json.dump(cfg,open('/tmp/phsweep_cfg.json','w'))
        g=dict(globals()); g['A_']=list(A_); g['A_'][4]='/tmp/phsweep_cfg.json'
        head=head.replace("args = sys.argv[sys.argv.index('--')+1:]","args = A_")
        exec(head, g)
        center=g['center']; x=g['x']; up=g['up']; n=g['n']; P=g['P']; arm=g['arm']; body=g['body']; vg=g['vg']
        def loc(p):
            d=np.asarray(p)-center; return np.array([d@x, d@up, d@n])*1000
        for f in ('index','middle','ring','pinky'):
            pts=[loc(np.array(arm.matrix_world@arm.pose.bones['%s_0%d_r'%(f,j)].head)) for j in (1,2,3)]+[loc(np.array(arm.matrix_world@arm.pose.bones['%s_03_r'%f].tail))]
            print('C10',m,f,' '.join('('+' '.join('%.0f'%q for q in p)+')' for p in pts))
        # finger crossing: for each pair, skin verts of one inside the other's x-up footprint and closer to screen? simple: check min distance between skin sets
        SS={}
        for f in ('index','middle','ring','pinky'):
            ids=[v.index for v in body.data.vertices if sum(gg.weight for gg in v.groups if vg.get(gg.group,'').startswith(f) and vg.get(gg.group,'').endswith('_r'))>0.3]
            SS[f]=np.array([loc(P[i]) for i in ids])
        fl=('index','middle','ring','pinky')
        for i in range(4):
            for j in range(i+1,4):
                A=SS[fl[i]]; B=SS[fl[j]]
                dmin=min(np.linalg.norm(A[k:k+200,None,:]-B[None,:,:],axis=2).min() for k in range(0,len(A),200))
                print('C10',m,'dist',fl[i][:3],fl[j][:3],'%.1f'%dmin)
if mode=='c11':
    for tz in (-60,-30,0,32,60,90,120):
     for tx in ((20,0,0),(20,20,20),(40,0,0),(-10,0,0)):
        cfg=copy.deepcopy(base_cfg)
        up0=np.array(cfg['arms']['r']['fwd'],float); palm=np.array(cfg['arms']['r']['palm'],float)
        a=palm/np.linalg.norm(palm); tt=math.radians(-90)
        u=up0*math.cos(tt)+np.cross(a,up0)*math.sin(tt)+a*np.dot(a,up0)*(1-math.cos(tt))
        u=u/np.linalg.norm(u)
        nn=palm-u*np.dot(palm,u); nn/=np.linalg.norm(nn); xx=np.cross(u,nn)
        cfg['phone']={'slide':0.0,'offset':(xx*-0.075).tolist(),'up':u.tolist()}
        fg=cfg['arms']['r']['fingers']; fg['spread']={'pinky':-10}; fg['adduct']=0
        for f in ('index','ring','pinky'): fg['curls'][f]=[-25,5,60]
        fg['curls']['middle']=[-25,5,90]
        fg['thumb']=list(tx)+[tz]
        extrep2(cfg,'tz%d tx%s'%(tz,tx))
