import bpy, numpy as np, sys
from mathutils import Vector
sys.path.insert(0,'/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
args=sys.argv[sys.argv.index('--')+1:]
who,act,fr,c=args[0],args[1],int(args[2]),args[3]
W=who.capitalize(); D=np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
fi=int(np.argmin(np.abs(D['frames|'+act]-fr)))
V=D[f'{W}_Body|'+act][fi].astype(float); T=D[f'{W}_Body|tris']
body=TriMesh(V,T)
S=np.load(f'/workspace/gra51_skin_layer/data/solved_g1_{who}_{act}_{fr}_{c}.npz'); TC=S['TC']
bpy.ops.wm.read_factory_settings(use_empty=True)
def mk(name,Vv,Tt,base,mark=()):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in Vv],[],[tuple(t) for t in Tt]); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    cols=np.tile(np.array(base,dtype=np.float32),(len(Vv),1))
    for t in mark: cols[Tt[t]]=(1,0,0,1)
    at.data.foreach_set('color',cols.ravel()); return o
mk('body',V,T,(0.85,0.62,0.5,1))
C0=S['C0'].astype(float); C1=S['C'].astype(float)
b0=np.unique(overlap_pairs(body,TriMesh(C0,TC))[1]); b1=np.unique(overlap_pairs(body,TriMesh(C1,TC))[1])
o0=mk('before',C0,TC,(0.3,0.4,0.8,1),b0)
o1=mk('after',C1+np.array([0.8,0,0]),TC,(0.3,0.4,0.8,1),b1)
mk('body2',V+np.array([0.8,0,0]),T,(0.85,0.62,0.5,1))
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='VERTEX'
sc.render.resolution_x=1200; sc.render.resolution_y=800
cam_d=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cam_d); sc.collection.objects.link(cam); sc.camera=cam
cam_d.type='ORTHO'
P=np.vstack([C0[TC[b0]].reshape(-1,3), C1[TC[b1]].reshape(-1,3)]) if len(b0) else V
pc=(P.min(0)+P.max(0))/2 + np.array([0.4,0,0])
cam_d.ortho_scale=1.2
cam.location=pc+np.array([0,-4,0]); cam.rotation_euler=(1.5708,0,0)
sc.render.filepath=f'/workspace/gra51_skin_layer/renders/insp_{who}_{act}_{fr}_{c}.png'
bpy.ops.render.render(write_still=True)
