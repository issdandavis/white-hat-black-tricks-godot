import bpy, sys
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from hair_build import Frame
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
sc=bpy.context.scene
sc.render.resolution_x=700; sc.render.resolution_y=800
cL, cR = eye_centers('Mara')
c=Vector((np.array(cL)+np.array(cR))/2)
c2=c+Vector((0,0,0.03))
cam_d=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_d); sc.collection.objects.link(cam); cam_d.lens=85
cam.location=c2+Vector((0,-0.85,0)); cam.rotation_euler=(c2-cam.location).normalized().to_track_quat('-Z','Y').to_euler(); sc.camera=cam
bpy.context.view_layer.update()
def proj(P):
    out=[]
    for p in P:
        co=world_to_camera_view(sc, cam, Vector(p))
        out.append((co.x*700, (1-co.y)*800))
    return np.array(out)
cu=ob.data
n=len(cu.points)
pos=np.zeros(n*3); cu.position_data.foreach_get('vector', pos); pos=pos.reshape(-1,3)
off=[c.first_point_index for c in cu.curves]+[n]
F=Frame('Mara')
roots=np.array([pos[off[i]] for i in range(9000,11600)])
tips=np.array([pos[off[i+1]-1] for i in range(9000,11600)])
pr=proj(roots); pt=proj(tips)
print('bang root pix y', np.round(np.percentile(pr[:,1],[5,25,50,75,95]),1), 'x', np.round(np.percentile(pr[:,0],[5,50,95]),1))
print('bang tip pix y', np.round(np.percentile(pt[:,1],[5,25,50,75,95]),1))
V,T,N,UV=eval_mesh(bpy.data.objects['Mara_Hair'])
L=F.L(V)
front=V[(L[:,1]>0.0)&(np.abs(L[:,0])<0.03)]
pf=proj(front)
print('front shell pix y', np.round(np.percentile(pf[:,1],[5,50,95,100]),1), 'n', len(front))
# lowest front shell
Lf=F.L(front)
low=front[Lf[:,2] < np.percentile(Lf[:,2], 10)]
print('low front shell pix y', np.round(np.percentile(proj(low)[:,1],[5,50,95]),1), 'z', np.round(np.percentile(Lf[:,2],[0,10]),3))
