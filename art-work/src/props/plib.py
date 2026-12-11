"""Graphy 2 prop helper (own code). Build in millimetres, export in metres. Origin = bottom centre (floor contact),
front of the prop = Blender -Y  (= +Z in Godot after glTF export). All geometry made from scratch here, no photos used as textures."""
import bpy, bmesh, math, os, json
from mathutils import Vector, Matrix, Euler
def _E(r): return Euler([math.radians(x) for x in r], 'XYZ').to_matrix().to_4x4()
MM = 0.001
ROOT = "/workspace/college-hacker-game/art-work/props"

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)

_mats = {}
def mat(name, col, rough=0.5, metal=0.0, emit=None, alpha=None, spec=0.5, coat=0.0):
    if name in _mats and name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    P = m.node_tree.nodes["Principled BSDF"]
    c = col if len(col) == 4 else (*col, 1)
    if isinstance(c[0], int) or max(c[:3]) > 1.0:   # 0-255 or hex-ish tuple
        c = tuple(x / 255 for x in c[:3]) + (1,)
    # srgb -> linear is done by Blender for hex helpers below; here colours are treated as linear already
    P.inputs["Base Color"].default_value = c; P.inputs["Roughness"].default_value = rough; P.inputs["Metallic"].default_value = metal
    P.inputs["Specular IOR Level"].default_value = spec
    if coat: P.inputs["Coat Weight"].default_value = coat
    if emit is not None:
        P.inputs["Emission Color"].default_value = (*emit, 1); P.inputs["Emission Strength"].default_value = 1.0
    if alpha is not None:
        P.inputs["Alpha"].default_value = alpha; m.surface_render_method = "BLENDED"
    _mats[name] = m; return m

def hexc(h):
    h = h.lstrip("#"); r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), 1)

def hmat(name, hexcol, rough=0.5, metal=0.0, **k): return mat(name, hexc(hexcol), rough, metal, **k)

def img_mat(name, path, rough=0.6, metal=0.0, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.image.pack()
    nt.links.new(t.outputs["Color"], P.inputs["Base Color"])
    if alpha:
        nt.links.new(t.outputs["Alpha"], P.inputs["Alpha"]); m.surface_render_method = "DITHERED"
    P.inputs["Roughness"].default_value = rough; P.inputs["Metallic"].default_value = metal
    return m

def _finish(ob, smooth_angle=35, bevel=0.0, bevel_seg=2):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(me)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(smooth_angle): e.smooth = False
        elif len(e.link_faces) == 1: e.smooth = False
    bm.to_mesh(me); bm.free()
    return ob

def _obj(name, bm, m, collection=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if m is not None: ob.data.materials.append(m)
    return ob

def bevel_apply(ob, w_mm, seg=2, angle=40):
    md = ob.modifiers.new("bv", "BEVEL"); md.width = w_mm * MM; md.segments = seg; md.limit_method = "ANGLE"; md.angle_limit = math.radians(angle)
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.ops.object.modifier_apply(modifier="bv")

def box(name, c, s, m, bevel=0.0, seg=2, rot=(0, 0, 0)):
    """c = centre (x,y,z) mm, s = size (x,y,z) mm, rot degrees XYZ"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * s[0] * MM, v.co.y * s[1] * MM, v.co.z * s[2] * MM))
    # box UVs 0-1 on every face for simple label use
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l, uvc in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = uvc
    ob = _obj(name, bm, m)
    ob.matrix_world = Matrix.Translation(Vector(c) * MM) @ _E(rot)
    bpy.context.view_layer.update()
    if bevel: bevel_apply(ob, bevel, seg)
    return _finish(ob)

def rrect_pts(w, d, r, n=6):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def slab(name, pts, z0, z1, m, c=(0, 0, 0), bevel=0.0, taper=None):
    """extrude a 2D outline (mm points) from z0 to z1 (mm). taper=(top_scale)"""
    bm = bmesh.new(); n = len(pts)
    bot = [bm.verts.new((p[0] * MM, p[1] * MM, z0 * MM)) for p in pts]
    ts = taper or 1.0
    top = [bm.verts.new((p[0] * MM * ts, p[1] * MM * ts, z1 * MM)) for p in pts]
    bm.faces.new(bot[::-1]); bm.faces.new(top)
    for i in range(n): bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
    ob = _obj(name, bm, m); ob.location = Vector(c) * MM
    if bevel: bevel_apply(ob, bevel)
    return _finish(ob)

def lathe(name, prof, m, c=(0, 0, 0), seg=40, axis="Z", rot=(0, 0, 0), smooth_angle=50, uvs=True):
    """prof = [(r_mm, z_mm), ...] from bottom to top. Closed to the axis automatically if the first/last r > 0."""
    bm = bmesh.new(); rows = []
    for (r, z) in prof:
        rows.append([bm.verts.new((r * MM * math.cos(2 * math.pi * k / seg), r * MM * math.sin(2 * math.pi * k / seg), z * MM)) for k in range(seg)])
    for i in range(len(rows) - 1):
        for k in range(seg):
            a, b = rows[i][k], rows[i][(k + 1) % seg]; c2, d = rows[i + 1][(k + 1) % seg], rows[i + 1][k]
            if prof[i][0] == 0 and prof[i + 1][0] == 0: continue
            if prof[i][0] == 0: bm.faces.new((a, c2, d)) if False else None
            try: bm.faces.new((a, b, c2, d))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    for end in (rows[0], rows[-1]):
        if prof[rows.index(end)][0] > 0:
            try: bm.faces.new(end if end is rows[-1] else end[::-1])
            except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if uvs:   # cylindrical UVs: u = angle round the axis (tileable), v = height along the profile
        zs = [v.co.z for v in bm.verts]; z0, z1 = min(zs), max(zs); uv = bm.loops.layers.uv.verify()
        for f in bm.faces:
            us = [(math.atan2(l.vert.co.y, l.vert.co.x) / (2 * math.pi)) % 1.0 for l in f.loops]
            if max(us) - min(us) > 0.5: us = [u + 1.0 if u < 0.25 else u for u in us]
            for l, u in zip(f.loops, us):
                if abs(l.vert.co.x) + abs(l.vert.co.y) < 1e-9: u = sum(us) / len(us)   # pole vertex: average of the face
                l[uv].uv = (u, (l.vert.co.z - z0) / max(z1 - z0, 1e-9))
    ob = _obj(name, bm, m)
    ob.matrix_world = Matrix.Translation(Vector(c) * MM) @ _E(rot)
    bpy.context.view_layer.update()
    return _finish(ob, smooth_angle)

def cyl(name, c, r, h, m, seg=32, axis="Z", bevel=0.0, r2=None):
    prof = [(r, -h / 2), (r2 if r2 is not None else r, h / 2)]
    rot = {"Z": (0, 0, 0), "X": (0, 90, 0), "Y": (90, 0, 0)}[axis]
    ob = lathe(name, prof, m, c, seg, rot=rot)
    if bevel: bevel_apply(ob, bevel)
    return ob

def decal(name, c, w, h, m, facing="-Y", off=0.0, rot=0):
    """flat quad with 0-1 UVs. facing is the direction the quad looks."""
    bm = bmesh.new()
    vs = [bm.verts.new((x * w / 2 * MM, 0, z * h / 2 * MM)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.verify()
    for l, u in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = u
    ob = _obj(name, bm, m)
    # base quad lies in XZ looking +Y; rotate to requested facing
    R = {"+Y": (0, 0, 0), "-Y": (0, 0, 180), "+Z": (-90, 0, 0), "-Z": (90, 0, 0), "+X": (0, 0, -90), "-X": (0, 0, 90)}[facing]
    ob.matrix_world = Matrix.Translation(Vector(c) * MM) @ _E(R)
    if rot: ob.rotation_euler.rotate_axis("Y", math.radians(rot))
    return ob

def torus_arc(name, c, R, r, a0, a1, m, seg=24, ring=10, rot=(0, 0, 0), sx=1.0):
    bm = bmesh.new(); rows = []
    for i in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * i / seg); cx, cz = R * math.cos(a), R * math.sin(a)
        row = []
        for k in range(ring):
            b = 2 * math.pi * k / ring
            rr = R + r * math.cos(b); row.append(bm.verts.new((rr * math.cos(a) * MM * sx, r * math.sin(b) * MM * 0.0 + 0, rr * math.sin(a) * MM)))
            row[-1].co.y = r * math.sin(b) * MM
        rows.append(row)
    for i in range(seg):
        for k in range(ring): bm.faces.new((rows[i][k], rows[i][(k + 1) % ring], rows[i + 1][(k + 1) % ring], rows[i + 1][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _obj(name, bm, m)
    ob.matrix_world = Matrix.Translation(Vector(c) * MM) @ _E(rot)
    bpy.context.view_layer.update()
    return _finish(ob)

def tube_path(name, pts, r, m, ring=8):
    """round tube along 3D points (mm), r mm"""
    bm = bmesh.new(); rows = []
    P = [Vector(p) * MM for p in pts]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        a = t.cross(up).normalized(); b = t.cross(a).normalized()
        rows.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / ring) + b * math.sin(2 * math.pi * k / ring)) * r * MM) for k in range(ring)])
    for i in range(len(P) - 1):
        for k in range(ring): bm.faces.new((rows[i][k], rows[i][(k + 1) % ring], rows[i + 1][(k + 1) % ring], rows[i + 1][k]))
    for end in (rows[0][::-1], rows[-1]): bm.faces.new(end)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(_obj(name, bm, m), 60)

def join(name, objs):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); ob = bpy.context.active_object; ob.name = name; ob.data.name = name
    return ob

def tri_count(obs):
    dg = bpy.context.evaluated_depsgraph_get(); t = 0
    for o in obs:
        if o.type == "MESH": me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); t += len(me.loop_triangles)
    return t

def bbox_mm(obs):
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in obs:
        if o.type != "MESH": continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for i in range(3): mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return (mx - mn) / MM, mn / MM, mx / MM

def pbr_mat(name, albedo, normal=None, rough=None, rough_val=0.6, normal_strength=1.0):
    """Material with albedo + optional normal and roughness maps (all packed into the glb)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes["Principled BSDF"]
    def tex(path, nc):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.image.pack()
        if nc: t.image.colorspace_settings.name = "Non-Color"
        return t
    nt.links.new(tex(albedo, False).outputs["Color"], P.inputs["Base Color"])
    if normal:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex(normal, True).outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], P.inputs["Normal"])
    if rough: nt.links.new(tex(rough, True).outputs["Color"], P.inputs["Roughness"])
    else: P.inputs["Roughness"].default_value = rough_val
    return m

def export(name, folder, meshes, root_empty=None, extra=None, pivot_mm=None):
    """Re-centres so origin = bottom centre, writes glb + info json. meshes: list of objects. Markers (empties) are kept."""
    bpy.context.view_layer.update()
    size, mn, mx = bbox_mm(meshes)
    off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)) * MM
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    allobs = list(meshes) + [o for o in bpy.data.objects if o.type == "EMPTY" and o is not root]
    for o in allobs:
        if o.parent is None: o.parent = root
    root.location = -off
    pivot = None
    if pivot_mm is not None:   # inspect view: an empty 'InspectPivot' at the bounding-box centre; every mesh is parented under it
        cen = (Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, (mn.z + mx.z) / 2)) if pivot_mm == "centre" else Vector(pivot_mm)) * MM
        pivot = bpy.data.objects.new("InspectPivot", None); bpy.context.scene.collection.objects.link(pivot)
        pivot.parent = root; pivot.location = cen
        for o in allobs:
            if o.parent is root:
                o.parent = pivot; o.matrix_parent_inverse = Matrix.Translation(-cen)
        allobs = allobs + [pivot]
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT"); root.select_set(True)
    for o in allobs: o.select_set(True)
    out = os.path.join(ROOT, folder, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                              export_materials="EXPORT", export_image_format="AUTO")
    tris = tri_count(meshes)
    info = {"id": name, "size_mm_xyz_blender": [round(x, 2) for x in size], "tris": tris, "origin": "bottom centre", "front": "+Z in Godot (Blender -Y)"}
    if pivot is not None:
        info["inspect_pivot"] = "node 'InspectPivot' (child of the root) sits at the bounding-box centre; rotate THAT node to spin the object in place"
        info["pivot_height_above_base_mm"] = round(cen.z / MM - mn.z, 1)
    if extra: info.update(extra)
    json.dump(info, open(os.path.join(ROOT, folder, name + ".json"), "w"), indent=1)
    print("EXPORTED", name, [round(x, 1) for x in size], "mm", tris, "tris", os.path.getsize(out) // 1024, "KB")
    return info
