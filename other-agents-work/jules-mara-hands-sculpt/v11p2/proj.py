src=open('typedbg2.py').read()
exec(src.split("for side in ('l','r'):")[0])
from mathutils import Vector
cams={c['name']:c for c in cfg['cams']}
c=cams['close_side']
pos=Vector(c['pos']); look=Vector(c['look'])
q=(look-pos).to_track_quat('-Z','Y'); R=np.array(q.to_matrix())
lens=c.get('lens',50); W=960; H=640
def proj(p):
    v=R.T@(np.asarray(p)-np.array(pos))
    f=lens/36.0*W
    return (W/2+f*v[0]/-v[2], H/2+f*v[1]/-v[2])
for side in 'lr':
  for f in ['index','middle','ring','pinky','thumb']:
    pts=[np.array(arm.matrix_world@arm.pose.bones[f'{f}_0{j}_{side}'].head) for j in (1,2,3)]+[np.array(arm.matrix_world@arm.pose.bones[f'{f}_03_{side}'].tail)]
    print(side,f,' '.join('(%d,%d)'%proj(p) for p in pts))
# key corners
for r in (0,3):
  for kx in (-0.155,0.155):
    ky_g=0.585-r*0.027
    print('key',r,kx, 'top',proj((kx,-ky_g,0.787)),'near-front', proj((kx,-ky_g+0.011,0.787)))
print('deck front', proj((0.18,-0.38,0.783)), proj((-0.18,-0.38,0.783)), 'deck top near edge z', 0.783)
BW=bone_weights(body)
dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); me=ev.to_mesh()
PP=np.array([body.matrix_world@v.co for v in me.vertices])
import json
pts_out={}
for camname in ('close_side',):
  c=cams[camname]; pos=Vector(c['pos']); look=Vector(c['look'])
  R=np.array((look-pos).to_track_quat('-Z','Y').to_matrix()); lens=c.get('lens',50)
  for side,col in (('l','cyan'),('r','magenta')):
    for f,cc in (('pinky',col),('thumb','orange')):
      ids=[i for i in range(len(PP)) if sum(BW[i].get(f"{f}_0{j}_{side}",0.0) for j in (2,3))>0.5]
      for i in ids[::3]:
        u,v=proj(PP[i]); pts_out.setdefault(side+'_'+f,[]).append((float(u),float(v)))
  # key tops grid corners
  for r in range(4):
    ky=-0.585+r*0.027
    a=proj((-0.167,ky-0.011,0.787)); b=proj((0.167,ky-0.011,0.787)); pts_out.setdefault('keys',[]).append((tuple(map(float,a)),tuple(map(float,b))))
    a=proj((-0.167,ky+0.011,0.787)); b=proj((0.167,ky+0.011,0.787)); pts_out.setdefault('keys',[]).append((tuple(map(float,a)),tuple(map(float,b))))
  json.dump(pts_out,open('projskin_%s.json'%char,'w'))
  for side in 'lr':
    ids=[i for i in range(len(PP)) if sum(BW[i].get(f"pinky_0{j}_{side}",0.0) for j in (1,2,3))>0.3]
    Z=PP[ids]; k=np.argmin(Z[:,2]); print('pinky',side,'low skin',np.round(Z[k],4))
    ids=[i for i in range(len(PP)) if BW[i].get(f"pinky_03_{side}",0.0)>0.5]
    Z=PP[ids]; print('  pinky distal y range',Z[:,1].min().round(4),Z[:,1].max().round(4),'z min',Z[:,2].min().round(4))
