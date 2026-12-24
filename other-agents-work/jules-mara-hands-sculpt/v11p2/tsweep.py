import bpy, sys, json, math, itertools, copy
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
A_ = sys.argv[sys.argv.index('--')+1:]
char, blend, cfg_path, mode = A_[:4]
cfg0 = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(blend, f'../anim_out/{char}_tasks_cutscenes_v10.glb')
set_action(arm, clips['type_laptop_desk']); f0,f1=clips['type_laptop_desk'].frame_range
set_frame(f0+(f1-f0)*0.5)
axes={s:HandAxes(arm,s) for s in 'lr'}
base={pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
BW=bone_weights(body)
def reset():
    for pb in arm.pose.bones: pb.matrix_basis=base[pb.name].copy()
    bpy.context.view_layer.update()
def apply(cfg):
    reset()
    for s, rots in cfg.get('clav', {}).items():
        pb = arm.pose.bones.get(f'clavicle_{s}')
        pb.rotation_mode='QUATERNION'
        for ax,ang in rots:
            v={'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax]
            pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(v, math.radians(ang))
    bpy.context.view_layer.update()
    for s_, c in cfg.get('arms', {}).items():
        if 'wrist' in c: solve_arm_ik(arm, s_, c['wrist'], c.get('pole', [0, 0.3, 0]))
        if 'fwd' in c: orient_hand(arm, s_, axes[s_], c['fwd'], c['palm'])
        if 'fingers' in c:
            fg=c['fingers']; set_fingers(arm, s_, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
            for f_, sh_ in fg.get('shift', {}).items():
                for j_ in (1,):
                    pb_ = arm.pose.bones['%s_0%d_%s' % (f_, j_, s_)]
                    mw_ = arm.matrix_world @ pb_.matrix
                    mw_.translation = mw_.translation + Vector(sh_)
                    pb_.matrix = arm.matrix_world.inverted() @ mw_
                    bpy.context.view_layer.update()
    _b={pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
    arm.animation_data.action=None
    for pb in arm.pose.bones: pb.matrix_basis=_b[pb.name]
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); be=body.evaluated_get(dg); mev=be.to_mesh()
    M=np.array(be.matrix_world)
    return np.array([tuple(v.co) for v in mev.vertices])@M[:3,:3].T+M[:3,3]
def fpts(f,side,P,joints=(1,2,3)):
    ids=[i for i in range(len(P)) if sum(BW[i].get(f"{f}_0{j}_{side}",0.0) for j in joints)>0.3]
    return P[ids]
def bh(n): return np.array(arm.matrix_world@arm.pose.bones[n].head)
def bt(n): return np.array(arm.matrix_world@arm.pose.bones[n].tail)
from mathutils import Vector
_c=[c for c in cfg0['cams'] if c['name']=='close_side'][0]
_pos=np.array(_c['pos']); _R=np.array((Vector(_c['look'])-Vector(_c['pos'])).to_track_quat('-Z','Y').to_matrix()); _f=_c.get('lens',50)/36.0*960
def proj(p):
    v=_R.T@(np.asarray(p)-_pos); return (480+_f*v[0]/-v[2], 320+_f*v[1]/-v[2])
def imgmetric(P):
    out=[]
    for f in ('pinky','thumb'):
        Z=fpts(f,'r',P,(3,))
        t=bt(f+'_03_r'); Z=Z[np.linalg.norm(Z-t,axis=1)<0.014]
        pr=[proj(p) for p in Z]
        zz=Z[:,2].min(); cand=[i for i in range(len(Z)) if Z[i,2]<zz+0.0025]
        k=max(cand,key=lambda i:pr[i][1])
        u,v=pr[k]; p=Z[k]
        ku,kv=proj((p[0],p[1],0.787))
        out.append('%s_r lowPx v %.0f vs keytop-at-same-xy v %.0f  below-by %+.0fpx (pt y %.3f z %.3f)'%(f,v,kv,v-kv,p[1],p[2]))
    return ' || '.join(out)
def report(P):
    return imgmetric(P)+' | '+_report(P)
def _report(P):
    out=[]
    for f in ('thumb','pinky','index'):
        Z=fpts(f,'l',P); k=np.argmin(Z[:,2])
        pts=[bh(f'{f}_0{j}_l') for j in (1,2,3)]+[bt(f'{f}_03_l')]
        seg=[pts[j+1]-pts[j] for j in range(3)]
        pit=[round(math.degrees(math.asin(s[2]/np.linalg.norm(s)))) for s in seg]
        out.append('%s low %.3f y %.3f x %.3f tip y %.3f z %.3f pit %s'%(f,Z[k,2],Z[k,1],Z[k,0],pts[3][1],pts[3][2],pit))
    return ' | '.join(out)
if mode=='imgpinky':
    for p1,p2,p3 in itertools.product((-55,-48,-40,-32,-24),(60,50,44,34,24),(6,-10,-25)):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr': cfg['arms'][sd]['fingers']['curls']['pinky']=[p1,p2,p3]
        P=apply(cfg)
        print('PK',p1,p2,p3,report(P))
if mode=='imgthumb':
    for t1,t2,t3,tz in itertools.product((15,25,35),(0,-10,-20),(-8,-20,-30),(25,)):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr': cfg['arms'][sd]['fingers']['thumb']=[t1,t2,t3,tz]
        P=apply(cfg)
        print('TH',t1,t2,t3,tz,report(P))
if mode=='sil':
    for p1,p2,p3 in itertools.product((-32,-28,-24,-20,-16),(44,50,56,62),(6,0,-8)):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr': cfg['arms'][sd]['fingers']['curls']['pinky']=[p1,p2,p3]
        P=apply(cfg)
        Z=fpts('pinky','r',P,(1,2,3))
        pr=[proj(p) for p in Z]
        k=max(range(len(pr)),key=lambda i:pr[i][1])
        Zt=fpts('pinky','r',P,(3,)); zt=Zt[:,2].min()
        print('SIL',p1,p2,p3,'silBottomV %.0f'%pr[k][1],'at',np.round(Z[k],3),'tipLowZ %.4f'%zt, 'tipY %.3f'%bt('pinky_03_r')[1])
if mode=='roll2':
    for roll in (-14,-12,-10,-8,-6):
      for dz in (-0.004,-0.002,0.0,0.002):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr':
            a=cfg['arms'][sd]
            fwd=np.array(a['fwd'],float); palm=np.array(a['palm'],float)
            ax=fwd/np.linalg.norm(fwd); t=math.radians(roll if sd=='l' else -roll)
            a['palm']=(palm*math.cos(t)+np.cross(ax,palm)*math.sin(t)+ax*np.dot(ax,palm)*(1-math.cos(t))).tolist()
            a['wrist'][2]+=dz
        P=apply(cfg)
        out=[]
        for f in ('pinky','thumb','index','middle','ring'):
            Z=fpts(f,'r',P,(1,2,3)); out.append('%s %.3f'%(f[:2],Z[:,2].min()))
        def tb(f):
            Z=fpts(f,'r',P,(3,)); t=bt(f+'_03_r'); Z=Z[np.linalg.norm(Z-t,axis=1)<0.014]
            pr=[proj(p) for p in Z]; zz=Z[:,2].min(); cand=[i for i in range(len(Z)) if Z[i,2]<zz+0.0025]
            k=max(cand,key=lambda i:pr[i][1]); u,v=pr[k]; ku,kv=proj((Z[k][0],Z[k][1],0.787))
            return v-kv
        print('ROLL',roll,dz,'pinkyTip %+.0f thumbTip %+.0f'%(tb('pinky'),tb('thumb')),' | '.join(out))
if mode=='roll':
    for roll in (-20,-15,-10,-5,0,5,10,15,20):
      for dz in (0.0,0.005,0.010):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr':
            a=cfg['arms'][sd]
            fwd=np.array(a['fwd'],float); palm=np.array(a['palm'],float)
            ax=fwd/np.linalg.norm(fwd); t=math.radians(roll if sd=='l' else -roll)
            a['palm']=(palm*math.cos(t)+np.cross(ax,palm)*math.sin(t)+ax*np.dot(ax,palm)*(1-math.cos(t))).tolist()
            a['wrist'][2]+=dz
        P=apply(cfg)
        out=[]
        for f in ('pinky','thumb','index','middle'):
            Z=fpts(f,'r',P,(1,2,3)); out.append('%s low %.3f'%(f,Z[:,2].min()))
        Z=fpts('pinky','r',P,(3,)); t=bt('pinky_03_r'); Z=Z[np.linalg.norm(Z-t,axis=1)<0.014]
        pr=[proj(p) for p in Z]; zz=Z[:,2].min(); cand=[i for i in range(len(Z)) if Z[i,2]<zz+0.0025]
        k=max(cand,key=lambda i:pr[i][1]); u,v=pr[k]; ku,kv=proj((Z[k][0],Z[k][1],0.787))
        print('ROLL',roll,dz,'pinkyTipBelow %+.0fpx'%(v-kv),' | '.join(out))
if mode=='pk3':
    for p1,p2,p3 in itertools.product((-32,-40,-48),(44,34,24,14,4),(6,-6,-18,-30)):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr': cfg['arms'][sd]['fingers']['curls']['pinky']=[p1,p2,p3]
        P=apply(cfg)
        pts=[bh('pinky_0%d_r'%j) for j in (1,2,3)]+[bt('pinky_03_r')]
        seg=[pts[j+1]-pts[j] for j in range(3)]
        pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in seg]
        Z=fpts('pinky','r',P,(3,)); t=bt('pinky_03_r'); Z=Z[np.linalg.norm(Z-t,axis=1)<0.014]
        pr=[proj(p) for p in Z]; zz=Z[:,2].min(); cand=[i for i in range(len(Z)) if Z[i,2]<zz+0.0025]
        k=max(cand,key=lambda i:pr[i][1]); u,v=pr[k]; ku,kv=proj((Z[k][0],Z[k][1],0.787))
        Zall=fpts('pinky','r',P,(1,2,3))
        print('PK3',p1,p2,p3,'pit',pit,'tipY %.3f'%t[1],'lowZ %.4f'%Zall[:,2].min(),'tipBelow %+.0fpx'%(v-kv))
if mode=='pk4':
    for p1,p2,p3 in itertools.product((-30,-32,-34),(40,44,48,52),(6,0,-6)):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr': cfg['arms'][sd]['fingers']['curls']['pinky']=[p1,p2,p3]
        P=apply(cfg)
        pts=[bh('pinky_0%d_r'%j) for j in (1,2,3)]+[bt('pinky_03_r')]
        seg=[pts[j+1]-pts[j] for j in range(3)]
        pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in seg]
        Zall=fpts('pinky','r',P,(1,2,3)); t=bt('pinky_03_r')
        print('PK4',p1,p2,p3,'pit',pit,'tipY %.3f'%t[1],'lowZ %.4f'%Zall[:,2].min())
if mode=='pk5':
    for p1,p2,p3 in itertools.product((-32,-36,-40),(40,44,48,52,56),(6,12,18)):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr': cfg['arms'][sd]['fingers']['curls']['pinky']=[p1,p2,p3]
        P=apply(cfg)
        out=[]
        for sd in 'lr':
            pts=[bh('pinky_0%d_'%j+sd) for j in (1,2,3)]+[bt('pinky_03_'+sd)]
            seg=[pts[j+1]-pts[j] for j in range(3)]
            pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in seg]
            Z=fpts('pinky',sd,P,(3,)); Zall=fpts('pinky',sd,P,(1,2,3))
            out.append('%s pit %s lowZ %.4f tipLow %.4f tipY %.3f pipZ %.3f'%(sd,pit,Zall[:,2].min(),Z[:,2].min(),pts[3][1],pts[1][2]))
        print('PK5',p1,p2,p3,' || '.join(out))
if mode=='pk6x':
    for pk in ((-36,48,6),(-36,52,6),(-40,52,6),(-40,56,6)):
      for dz in (0,-0.003,-0.005,-0.007):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr':
            cfg['arms'][sd]['fingers']['curls']['pinky']=list(pk)
            cfg['arms'][sd]['fingers']['shift']={'pinky':[0,0,dz]}
        P=apply(cfg)
        out=[]
        for sd in 'lr':
            pts=[bh('pinky_0%d_'%j+sd) for j in (1,2,3)]+[bt('pinky_03_'+sd)]
            seg=[pts[j+1]-pts[j] for j in range(3)]
            pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in seg]
            Zall=fpts('pinky',sd,P,(1,2,3)); Zbase=fpts('pinky',sd,P,(1,))
            out.append('%s pit %s lowZ %.4f tipY %.3f mcp %.3f proxLow %.4f'%(sd,pit,Zall[:,2].min(),pts[3][1],pts[0][2],Zbase[:,2].min()))
        print('PK6',pk,dz,' || '.join(out))
if mode=='img':
    P=apply(cfg0); print('IMG q17',report(P))
if mode=='pinky2':
    for p1,p2,p3 in itertools.product((-55,-48,-40),(60,50,40),(6,-10,-25)):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr': cfg['arms'][sd]['fingers']['curls']['pinky']=[p1,p2,p3]
        P=apply(cfg)
        print('PK',p1,p2,p3,report(P))
if mode=='pinky':
    for p1,p2,p3 in itertools.product((-32,-24,-16,-8,0),(44,34,24,14),(6,0,-10,-20)):
        cfg=copy.deepcopy(cfg0)
        for s in 'lr': cfg['arms'][s]['fingers']['curls']['pinky']=[p1,p2,p3]
        P=apply(cfg)
        print('PK',p1,p2,p3,report(P))
elif mode=='thumb':
    for t1,t2,t3,tz in itertools.product((15,25,35),(0,-10,-20,-30),(-8,-20,-30),(25,35,45)):
        cfg=copy.deepcopy(cfg0)
        for s in 'lr': cfg['arms'][s]['fingers']['thumb']=[t1,t2,t3,tz]
        P=apply(cfg)
        print('TH',t1,t2,t3,tz,report(P))

if mode=='cfgcheck':
    P=apply(cfg0)
    for sd in 'lr':
        for f in ('index','middle','ring','pinky','thumb'):
            pts=[bh('%s_0%d_'%(f,j)+sd) for j in (1,2,3)]+[bt('%s_03_'%f+sd)]
            seg=[pts[j+1]-pts[j] for j in range(3)]
            pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in seg]
            Z=fpts(f,sd,P,(1,2,3))
            print('CFG',sd,f,'pit',pit,'lowskin %.4f'%Z[:,2].min(),'tip',np.round(pts[3],3),'mcp',np.round(pts[0],3))
def roth(a,roll):
    fwd=np.array(a['fwd'],float); palm=np.array(a['palm'],float)
    ax=fwd/np.linalg.norm(fwd); t=math.radians(roll)
    return (palm*math.cos(t)+np.cross(ax,palm)*math.sin(t)+ax*np.dot(ax,palm)*(1-math.cos(t))).tolist()
def rep5(P):
    out=[]
    for sd in 'lr':
        o=[]
        for f in ('index','middle','ring','pinky','thumb'):
            pts=[bh('%s_0%d_'%(f,j)+sd) for j in (1,2,3)]+[bt('%s_03_'%f+sd)]
            seg=[pts[j+1]-pts[j] for j in range(3)]
            pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in seg]
            Z=fpts(f,sd,P,(1,2,3))
            o.append('%s %s %.4f'%(f[:3],pit,Z[:,2].min()))
        out.append(sd+': '+' | '.join(o))
    return ' || '.join(out)
if mode=='roll3':
    cfgb=copy.deepcopy(cfg0)
    for sd in 'lr': cfgb['arms'][sd]['fingers'].pop('shift',None)
    for roll in (-30,-25,-20,-15,-10,-5,0,5,10,15,20,25,30):
        cfg=copy.deepcopy(cfgb)
        for sd in 'lr':
            a=cfg['arms'][sd]; a['palm']=roth(a, roll if sd=='l' else -roll)
        P=apply(cfg)
        print('ROLL3',roll,rep5(P))
if mode=='cfgcheck2':
    P=apply(cfg0); print('CC',rep5(P))
if mode=='roll4':
    cfgb=copy.deepcopy(cfg0)
    for sd in 'lr': cfgb['arms'][sd]['fingers'].pop('shift',None)
    for pk in ((-32,40,-6),(-40,52,6),(-36,48,6),(-32,48,6)):
      for roll in (-12,-9,-6):
       for dz in (0.0,-0.003):
        cfg=copy.deepcopy(cfgb)
        for sd in 'lr':
            a=cfg['arms'][sd]; a['palm']=roth(a, roll if sd=='l' else -roll); a['wrist'][2]+=dz
            a['fingers']['curls']['pinky']=list(pk)
        P=apply(cfg)
        print('ROLL4',pk,roll,dz,rep5(P))
if mode=='roll5':
    cfgb=copy.deepcopy(cfg0)
    for sd in 'lr': cfgb['arms'][sd]['fingers'].pop('shift',None)
    for roll in (-9,):
        cfg=copy.deepcopy(cfgb)
        for sd in 'lr':
            a=cfg['arms'][sd]; a['palm']=roth(a, roll if sd=='l' else -roll)
            a['fingers']['curls']['pinky']=[-40,52,6] if 'jules' in blend else [-40,52,6]
        cfgbase=cfg
        for f,dv in [('index',(0,4,8)),('ring',(0,-4,-8)),('thumb',None)]:
            for d in dv:
                cfg=copy.deepcopy(cfgbase)
                for sd in 'lr':
                    cu=cfg['arms'][sd]['fingers']['curls'][f]; cfg['arms'][sd]['fingers']['curls'][f]=[cu[0],cu[1]+d,cu[2]+d]
                P=apply(cfg); print('R5',f,'pipdip',d,rep5(P))
        for d in (0,6,12,18):
            cfg=copy.deepcopy(cfgbase)
            for sd in 'lr':
                cu=cfg['arms'][sd]['fingers']['thumb']; cfg['arms'][sd]['fingers']['thumb']=[cu[0]+d,cu[1],cu[2],cu[3]]
            P=apply(cfg); print('R5 thumb base+',d,rep5(P))
        for d in (6,12,18):
            cfg=copy.deepcopy(cfgbase)
            for sd in 'lr':
                cu=cfg['arms'][sd]['fingers']['thumb']; cfg['arms'][sd]['fingers']['thumb']=[cu[0],cu[1]+d,cu[2]+d,cu[3]]
            P=apply(cfg); print('R5 thumb mid/tip+',d,rep5(P))
if mode=='roll6':
    cfgb=copy.deepcopy(cfg0)
    for sd in 'lr': cfgb['arms'][sd]['fingers'].pop('shift',None)
    cfg0b=copy.deepcopy(cfgb)
    for sd in 'lr':
        a=cfgb['arms'][sd]; a['palm']=roth(a, -9 if sd=='l' else 9)
        a['fingers']['curls']['pinky']=[-40,52,6]
    for d1 in (0,10,20,30):
      for d2 in (0,10,20):
        cfg=copy.deepcopy(cfgb)
        for sd in 'lr':
            cu=cfg['arms'][sd]['fingers']['thumb']; cfg['arms'][sd]['fingers']['thumb']=[cu[0]+d1,cu[1]+d2,cu[2]+d2,cu[3]]
        P=apply(cfg)
        out=[]
        for sd in 'lr':
            Z=fpts('thumb',sd,P,(1,2,3)); out.append('%s thu low %.4f tip %s'%(sd,Z[:,2].min(),np.round(bt('thumb_03_'+sd),3)))
        print('R6 thumb +%d +%d'%(d1,d2),' | '.join(out))
if mode=='roll7':
    for tag in ('orig',):
        P=apply(cfg0)
        for sd in 'lr':
            Z=fpts('thumb',sd,P,(1,2,3)); print('R7 q21',sd,'thu low %.4f'%Z[:,2].min(),'tip',np.round(bt('thumb_03_'+sd),3),'mcp',np.round(bh('thumb_01_'+sd),3))
    cfgb=copy.deepcopy(cfg0)
    for sd in 'lr': cfgb['arms'][sd]['fingers'].pop('shift',None)
    for sd in 'lr':
        a=cfgb['arms'][sd]; a['palm']=roth(a, -9 if sd=='l' else 9)
        a['fingers']['curls']['pinky']=[-40,52,6]
    for d2 in (10,12,14,16,22,24):
        cfg=copy.deepcopy(cfgb)
        for sd in 'lr':
            cu=cfg['arms'][sd]['fingers']['thumb']; cfg['arms'][sd]['fingers']['thumb']=[cu[0],cu[1]+d2,cu[2]+d2,cu[3]]
        P=apply(cfg)
        for sd in 'l':
            Z=fpts('thumb',sd,P,(1,2,3)); print('R7 roll9 thumb mid/tip +%d'%d2,sd,'thu low %.4f'%Z[:,2].min(),'tip',np.round(bt('thumb_03_'+sd),3))
if mode=='idx':
    for dm in (0,4,8,12):
      for dp in (0,3,6):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr':
            cu=cfg['arms'][sd]['fingers']['curls']['index']; cfg['arms'][sd]['fingers']['curls']['index']=[cu[0]+dm,cu[1]+dp,cu[2]+dp]
        P=apply(cfg)
        o=[]
        for sd in 'l':
            pts=[bh('index_0%d_'%j+sd) for j in (1,2,3)]+[bt('index_03_'+sd)]
            pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in [pts[j+1]-pts[j] for j in range(3)]]
            o.append('%s %s %.4f tip %s'%(pit,sd,fpts('index',sd,P,(1,2,3))[:,2].min(),np.round(pts[3],3)))
        print('IDX mcp+%d pipdip+%d'%(dm,dp),' '.join(o))
if mode=='idx2':
    for d3 in (0,-4,-7.5,-10):
      for d2 in (0,3,6,9,12):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr':
            cu=cfg['arms'][sd]['fingers']['curls']['index']; cfg['arms'][sd]['fingers']['curls']['index']=[cu[0],cu[1]+d2,cu[2]+d3]
        P=apply(cfg)
        pts=[bh('index_0%d_l'%j) for j in (1,2,3)]+[bt('index_03_l')]
        pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in [pts[j+1]-pts[j] for j in range(3)]]
        print('IDX2 dip%+.1f pip%+d'%(d3,d2),pit,'low %.4f'%fpts('index','l',P,(1,2,3))[:,2].min(),'tip',np.round(pts[3],3))
    for roll in (-3,-6):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr':
            a=cfg['arms'][sd]; a['palm']=roth(a, roll if sd=='l' else -roll)
        P=apply(cfg); print('IDX2 extra roll',roll,rep5(P))
if mode=='idx3':
    for d3 in (-10,-13,-16):
      for d2 in (0,2,4):
       for dr in (0,2,4):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr':
            a=cfg['arms'][sd]
            if dr: a['palm']=roth(a, dr if sd=='l' else -dr)
            cu=a['fingers']['curls']['index']; a['fingers']['curls']['index']=[cu[0],cu[1]+d2,cu[2]+d3]
        P=apply(cfg)
        pts=[bh('index_0%d_l'%j) for j in (1,2,3)]+[bt('index_03_l')]
        pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in [pts[j+1]-pts[j] for j in range(3)]]
        o=[]
        for f in ('index','middle','ring','pinky','thumb'):
            o.append('%s %.4f'%(f[:3],fpts(f,'l',P,(1,2,3))[:,2].min()))
        print('IDX3 dip%+d pip%+d rollback%+d'%(d3,d2,dr),pit,' '.join(o))
if mode=='idx4':
    for d3,d2 in [(-16,4),(-16,6),(-14,5),(-13,4)]+([(-19,4),(-19,6),(-20,5),(-18,3)] if 'mara' in blend else []):
      for dz in (0.0,-0.001,-0.0015):
        cfg=copy.deepcopy(cfg0)
        for sd in 'lr':
            a=cfg['arms'][sd]; a['wrist'][2]+=dz
            cu=a['fingers']['curls']['index']; a['fingers']['curls']['index']=[cu[0],cu[1]+d2,cu[2]+d3]
        P=apply(cfg)
        pts=[bh('index_0%d_l'%j) for j in (1,2,3)]+[bt('index_03_l')]
        pit=[round(math.degrees(math.asin(q[2]/np.linalg.norm(q)))) for q in [pts[j+1]-pts[j] for j in range(3)]]
        o=[]
        for f in ('index','middle','ring','pinky','thumb'):
            o.append('%s %.4f'%(f[:3],fpts(f,'l',P,(1,2,3))[:,2].min()))
        print('IDX4 dip%+d pip%+d dz%+.4f'%(d3,d2,dz),pit,' '.join(o))
