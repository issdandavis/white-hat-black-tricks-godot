"""Add fingernail plates to sculpted hands. Usage: blender -b <sculpt.blend> -P nails.py -- <nails.json> <out.blend> <charname>"""
import bpy, sys, math, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import closest_on_polyline, smoothstep

args = sys.argv[sys.argv.index('--')+1:]
NJ, OUT, CHAR = args[0], args[1], args[2]
info = json.load(open(NJ))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me = body.data
basis = me.shape_keys.key_blocks[0]

# BVH of body in rest (basis) positions
verts = [tuple(basis.data[i].co) for i in range(len(me.vertices))]
polys = [tuple(p.vertices) for p in me.polygons]
bvh = BVHTree.FromPolygons(verts, polys)

NU, NV = 11, 13   # across, along

nail_objs = []
mat_name = f"{CHAR}_Nail"
mat = bpy.data.materials.get(mat_name)
if mat is None:
    mat = bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.38
    b.inputs['Metallic'].default_value = 0.0
    skin = tuple(float(x) for x in args[3].split(',')) if len(args) > 3 else (0.561, 0.373, 0.259)
    nail_col = tuple(min(1.0, c * 1.10 + add) for c, add in zip(skin, (0.07, 0.075, 0.07)))
    b.inputs['Base Color'].default_value = (*nail_col, 1.0)
    print("NAILCOL", skin, tuple(round(c,3) for c in nail_col))

for fi in info:
    side, f = fi['side'], fi['f']
    ch = [np.array(x) for x in fi['ch']]
    total, tip_s = fi['total'], fi['tip_s']
    js = fi['joints']
    dorsal = np.array(fi['dorsal'])
    # estimate finger half width at nail: cast across
    s0 = js[2] + 0.30 * (tip_s - js[2])
    s1 = tip_s - 0.17 * (tip_s - js[2])
    def point_at(s):
        # point on chain at arc length s (extend beyond tail)
        segl = [np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]
        if s >= total:
            d = (ch[3]-ch[2]) / segl[2]
            return ch[3] + d * (s - total), d
        acc = 0
        for k in range(3):
            if s <= acc + segl[k] or k == 2:
                d = (ch[k+1]-ch[k]) / segl[k]
                return ch[k] + d * (s - acc), d
            acc += segl[k]
    def frame(s):
        c, d = point_at(s)
        dn = dorsal - d * dorsal.dot(d); dn /= np.linalg.norm(dn)
        lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
        return c, d, dn, lat
    # measure half width
    c, d, dn, lat = frame((s0 + s1) * 0.5)
    hw = []
    for sgn in (1, -1):
        hit = bvh.ray_cast(Vector(c + dn * 0.001 + lat * sgn * 0.0), Vector(lat * sgn), 0.03)
        if hit[0] is not None:
            hw.append((np.array(hit[0]) - c).dot(lat * sgn))
    half_w = float(np.mean(hw)) if hw else 0.007
    nail_hw = half_w * (0.60 if f != 'thumb' else 0.58)

    V = []; F = []
    surf = []
    for j in range(NV):
        tv = j / (NV - 1)
        row = []
        for i in range(NU):
            tu = i / (NU - 1) * 2 - 1
            # outline: narrow at base (cuticle) slightly, rounded free edge
            s = s0 + (s1 - s0) * tv
            c, d, dn, lat = frame(s)
            wscale = 1.0
            # rounded corners at free edge and base
            if tv > 0.62:
                q = (tv - 0.62) / 0.38
                wscale = math.sqrt(max(0.04, 1 - q*q*0.80))
            if tv < 0.25:
                q = (0.25 - tv) / 0.25
                wscale = math.sqrt(max(0.2, 1 - q*q*0.45))
            u = tu * nail_hw * wscale
            # cast from above dorsal toward axis
            origin = c + lat * u + dn * 0.03
            hit = bvh.ray_cast(Vector(origin), Vector(-dn), 0.06)
            if hit[0] is None:
                p = c + lat * u + dn * 0.004
                nrm = dn
            else:
                p = np.array(hit[0]); nrm = np.array(hit[1])
            # lift: higher in middle, nail plate thickness
            edge = max(abs(tu), 0.0)
            lift = 0.00030 + 0.00030 * (1 - edge*edge) * (0.6 + 0.4*tv)
            # sink edges slightly into the skin so no gap
            if edge > 0.85 or tv < 0.06:
                lift = 0.00005
            p = p + nrm * lift
            row.append(p)
        surf.append(row)
    # build top and bottom (thickness) as a closed thin solid
    top_idx = {}
    bot_idx = {}
    for j in range(NV):
        for i in range(NU):
            top_idx[(i,j)] = len(V); V.append(surf[j][i])
    # bottom: push down along dorsal by thickness
    for j in range(NV):
        for i in range(NU):
            bot_idx[(i,j)] = len(V); V.append(surf[j][i] - dorsal * 0.0007)
    for j in range(NV-1):
        for i in range(NU-1):
            F.append((top_idx[(i,j)], top_idx[(i+1,j)], top_idx[(i+1,j+1)], top_idx[(i,j+1)]))
            F.append((bot_idx[(i,j)], bot_idx[(i,j+1)], bot_idx[(i+1,j+1)], bot_idx[(i+1,j)]))
    # sides
    border = []
    for i in range(NU): border.append((i, 0))
    for j in range(1, NV): border.append((NU-1, j))
    for i in range(NU-2, -1, -1): border.append((i, NV-1))
    for j in range(NV-2, 0, -1): border.append((0, j))
    for k in range(len(border)):
        a = border[k]; b = border[(k+1) % len(border)]
        F.append((top_idx[a], bot_idx[a], bot_idx[b], top_idx[b]))
    nm = f"{CHAR}_Nail_{f}_{side}"
    mesh = bpy.data.meshes.new(nm)
    mesh.from_pydata([tuple(v) for v in V], [], F)
    mesh.update()
    for p in mesh.polygons: p.use_smooth = True
    ca = mesh.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for j in range(NV):
        tv = j / (NV - 1)
        for i in range(NU):
            tu = i / (NU - 1) * 2 - 1
            base = nail_col
            lun = math.exp(-0.5 * ((tv - 0.08) / 0.10) ** 2) * (1 - tu*tu)
            free = smoothstep(0.80, 1.0, tv)
            k = 0.10 * lun + 0.12 * free
            shade = 1.0 - 0.10 * smoothstep(0.75, 1.0, abs(tu))
            col = tuple(min(1.0, (c + (1 - c) * k) * shade) for c in base)
            def s2l(x):
                return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
            coll = tuple(s2l(c) for c in col)
            ca.data[top_idx[(i,j)]].color = (*coll, 1.0)
            ca.data[bot_idx[(i,j)]].color = (*coll, 1.0)
    ob = bpy.data.objects.new(nm, mesh)
    bpy.context.scene.collection.objects.link(ob)
    mesh.materials.append(mat)
    nt = mat.node_tree
    if not any(n.type == 'VERTEX_COLOR' for n in nt.nodes):
        vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
        nt.links.new(vc.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    ob.parent = arm
    mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
    vg = ob.vertex_groups.new(name=f"{f}_03_{side}")
    vg.add(list(range(len(V))), 1.0, 'REPLACE')
    nail_objs.append(ob)
    print("NAIL", nm, "half_w mm", round(half_w*1000,2), "nail_hw mm", round(nail_hw*1000,2), "len mm", round((s1-s0)*1000,1))

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
