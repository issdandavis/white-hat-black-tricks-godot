
import bpy, sys, numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_mara_handhair_dec25/scripts')
from common import *
from hair_build import Frame
from surf import Surf
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('/workspace/college-hacker-game/art-work/cover_mara_handhair_dec25/models/mara_src_v11fix.glb', 'Mara')
F = Frame('Mara')
V,T,N,UV = eval_mesh(bpy.data.objects['Mara_Body'])
S = Surf(V,T)
L = F.L(V)
head = L[L[:,2] > -0.05]
hc = np.array([0.0, -0.06, 0.03])
print('head local bounds', head.min(0), head.max(0))
# profile: for slices of x, cast rays from front
def cast(origin_local, dir_local):
    o = F.W(origin_local)[0]; d = F.Wv(np.array(dir_local)); d = d/np.linalg.norm(d)
    from mathutils import Vector
    loc, nor, idx, dist = S.bvh.ray_cast(Vector(o), Vector(d))
    if loc is None: return None
    return F.L(np.array(loc))[0]
print('FRONT PROFILE: z rows, x cols -> fwd of surface')
xs = [-0.08,-0.06,-0.04,-0.02,0,0.02,0.04,0.06,0.08]
print('z\\x', xs)
for z in np.arange(0.12, -0.02, -0.01):
    row = []
    for x in xs:
        p = cast([x, 0.25, z], [0,-1,0])
        row.append(round(float(p[1]),3) if p is not None else None)
    print(round(float(z),3), row)
print('SIDE PROFILE: z rows -> |x| at y(fwd)= -0.02 and 0.02, left side')
for z in np.arange(0.11, -0.10, -0.01):
    row=[]
    for f in (-0.06,-0.02,0.02,0.06,-0.10):
        p = cast([0.25, f, z], [-1,0,0])
        row.append(round(float(p[0]),3) if p is not None else None)
    print(round(float(z),3), row)
print('TOP: x -> top z at fwd slices')
for f in (-0.12,-0.08,-0.04,0.0,0.04,0.08):
    row=[]
    for x in xs:
        p = cast([x, f, 0.3], [0,0,-1])
        row.append(round(float(p[2]),3) if p is not None else None)
    print(f, row)
# hair shell boundary
Vh,Th,Nh,_ = eval_mesh(bpy.data.objects['Mara_Hair'])
HL = F.L(Vh)
from hair_build import boundary_loops
loops = boundary_loops(Th, len(Vh))
for lp in loops:
    LL = F.L(Vh[lp])
    o = np.argsort(LL[:,0])
    print('loop', len(lp))
    for i in o[::max(1,len(o)//30)]:
        print('  ', np.round(LL[i],3))
