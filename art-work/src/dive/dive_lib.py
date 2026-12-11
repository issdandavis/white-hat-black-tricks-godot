"""Shared Blender helpers for the Dive kit (Lampwell Threshold + enemies). Ours. Run inside Blender 5.3."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
ART = "/workspace/college-hacker-game/art-work"
_IMG = {}; _MAT = {}
LW_TEX = ART + "/dive/lampwell/textures"
EN_TEX = ART + "/dive/enemies/textures"
def hexlin(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), a)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT.clear(); _IMG.clear()
    sc = bpy.context.scene; sc.render.fps = 30; sc.unit_settings.scale_length = 1.0
def img(path, non_color=False):
    if path in _IMG: return _IMG[path]
    im = bpy.data.images.load(path, check_existing=True)
    if non_color: im.colorspace_settings.name = "Non-Color"
    _IMG[path] = im; return im
def _gltf_out(nt):
    g = bpy.data.node_groups.get("glTF Material Output")
    if g is None:
        g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    n = nt.nodes.new("ShaderNodeGroup"); n.node_tree = g; return n
def mat_pbr(name, tex=None, folder=LW_TEX, res="2k", color=None, rough=0.6, metal=0.0, emit=None, emit_strength=0.0,
            alpha=None, tint=None):
    """tex = prefix of <tex>_albedo/_normal/_orm_<res>.jpg (any may be missing)."""
    if name in _MAT: return _MAT[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    P = nt.nodes["Principled BSDF"]
    P.inputs["Roughness"].default_value = rough; P.inputs["Metallic"].default_value = metal
    if color: P.inputs["Base Color"].default_value = hexlin(color)
    if tex:
        a = f"{folder}/{tex}_albedo_{res}.jpg"; nrm = f"{folder}/{tex}_normal_{res}.jpg"; orm = f"{folder}/{tex}_orm_{res}.jpg"
        if os.path.exists(a):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(a)
            if tint:
                mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
                mix.inputs["Factor"].default_value = 1.0; mix.inputs[7].default_value = hexlin(tint)
                nt.links.new(t.outputs["Color"], mix.inputs[6]); nt.links.new(mix.outputs[2], P.inputs["Base Color"])
            else: nt.links.new(t.outputs["Color"], P.inputs["Base Color"])
        if os.path.exists(nrm):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(nrm, True)
            nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], P.inputs["Normal"])
        if os.path.exists(orm):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(orm, True)
            sp = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(t.outputs["Color"], sp.inputs["Color"])
            nt.links.new(sp.outputs["Green"], P.inputs["Roughness"]); nt.links.new(sp.outputs["Blue"], P.inputs["Metallic"])
            go = _gltf_out(nt); nt.links.new(sp.outputs["Red"], go.inputs["Occlusion"])
    if emit:
        P.inputs["Emission Color"].default_value = hexlin(emit); P.inputs["Emission Strength"].default_value = emit_strength
    if alpha is not None:
        P.inputs["Alpha"].default_value = alpha; m.surface_render_method = "BLENDED"
    _MAT[name] = m; return m
def obj_from_bm(bm, name, mats, parent=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    if parent: o.parent = parent
    for p in me.polygons: p.use_smooth = True
    return o
def uv_box(o, tile=2.0, seed=0, faces_mat=None):
    """World-scale box projection (metres / tile), random offset per object so repeats do not line up."""
    me = o.data; r = random.Random(seed); ox, oy = r.random(), r.random()
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if ax == 2: u, w = v.x, v.y
            elif ax == 0: u, w = v.y * (1 if n.x > 0 else -1), v.z
            else: u, w = v.x * (-1 if n.y > 0 else 1), v.z
            uv[li].uv = (u / tile + ox, w / tile + oy)
def uv_cyl(o, radius, tile=2.0, seed=0):
    me = o.data; r = random.Random(seed); ox = r.random()
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    for p in me.polygons:
        cx = sum(me.vertices[me.vertices[i].index].co.x for i in p.vertices) / len(p.vertices)
        cy = sum(me.vertices[i].co.y for i in p.vertices) / len(p.vertices)
        a0 = math.atan2(cy, cx)
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            a = math.atan2(v.y, v.x)
            if a - a0 > math.pi: a -= 2 * math.pi
            if a0 - a > math.pi: a += 2 * math.pi
            if abs(p.normal.z) > 0.7: uv[li].uv = (v.x / tile + ox, v.y / tile)
            else: uv[li].uv = (a * radius / tile + ox, v.z / tile)
def bevel(o, width=0.01, seg=2, angle=40):
    m = o.modifiers.new("Bevel", "BEVEL"); m.width = width; m.segments = seg; m.limit_method = "ANGLE"; m.angle_limit = math.radians(angle)
    m.harden_normals = True
    w = o.modifiers.new("WN", "WEIGHTED_NORMAL"); w.keep_sharp = True
def sharp_by_angle(o, angle=40):
    """Unbevelled meshes (LOD1): split normals at hard edges so smooth shading does not pillow boxes."""
    bm = bmesh.new(); bm.from_mesh(o.data); lim = math.radians(angle)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim: e.smooth = False
    bm.to_mesh(o.data); bm.free()
def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old)
def box(bm, c, s, mat=0):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]: v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mat
    return r["verts"]
def cyl(bm, c, r1, r2, h, seg=24, mat=0, caps=True, prof=None):
    r = bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    for v in r["verts"]:
        if prof:
            a = math.atan2(v.co.y, v.co.x); k = prof(a); v.co.x *= k; v.co.y *= k
        v.co += Vector((c[0], c[1], c[2] + h / 2))
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mat
    return r["verts"]
def torus(bm, c, R, r, seg=32, rseg=8, mat=0, zscale=1.0):
    verts = []; rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; ring = []
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b) * zscale)) + Vector(c)
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(seg):
        for j in range(rseg):
            f = bm.faces.new((rings[i][j], rings[(i + 1) % seg][j], rings[(i + 1) % seg][(j + 1) % rseg], rings[i][(j + 1) % rseg]))
            f.material_index = mat
def ring(bm, c, r_in, r_out, h, seg=64, mat=0):
    """Flat annulus solid (coping / inlay)."""
    vs = []
    for z in (0, h):
        for r_ in (r_in, r_out):
            vs.append([bm.verts.new((c[0] + r_ * math.cos(2 * math.pi * i / seg), c[1] + r_ * math.sin(2 * math.pi * i / seg), c[2] + z)) for i in range(seg)])
    bi, bo, ti, to = vs
    for i in range(seg):
        j = (i + 1) % seg
        for q in ((ti[i], to[i], to[j], ti[j]), (bo[i], bi[i], bi[j], bo[j]), (bi[i], ti[i], ti[j], bi[j]), (to[i], bo[i], bo[j], to[j])):
            bm.faces.new(q).material_index = mat
def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)
def empty(name, parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    if parent: e.parent = parent
    return e
def export(root, path):
    bpy.ops.object.select_all(action="DESELECT")
    def sel(o):
        o.select_set(True)
        for c in o.children: sel(c)
    sel(root); bpy.context.view_layer.objects.active = root
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_animations=True,
                              export_animation_mode="ACTIONS", export_force_sampling=True, export_skins=True,
                              export_image_format="AUTO", export_tangents=True, export_yup=True)
    print("EXPORTED", path, os.path.getsize(path))
