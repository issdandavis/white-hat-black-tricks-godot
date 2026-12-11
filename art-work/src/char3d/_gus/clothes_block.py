ax = np.abs(mesh_co[:, 0])
# ---- Gus*: the last-bus driver. Faded transit-blue short-sleeve work shirt, navy knit sweater vest, charcoal work trousers,
# black leather work shoes, a navy wool skipper's cap with a black visor and braid (his "captain's hat", not regulation),
# a grey push-broom mustache, short grey sides, a big steel wristwatch (keeper of the 23:45 clock). One accent: a small
# antique-brass ship's-wheel pin on the cap. Original design by Graphy 2. PEYTON TO REVIEW ----
sh_x = abs(J["joint-l-shoulder"].x); elbow_x = abs(J["joint-l-elbow"].x)
sleeve_x = sh_x + 0.55 * (elbow_x - sh_x)               # short sleeves: a bit above mid upper-arm
hip_z = pelvis_z + 0.02
_ny = J["joint-neck"].y
print("GUS_LANDMARKS shoulder_x", round(sh_x, 3), "elbow_x", round(elbow_x, 3), "neck_z", round(neck_z, 3), "pelvis_z", round(pelvis_z, 3), "knee_z", round(knee_z, 3), "ankle_z", round(ankle_z, 3), "Ez", round(Ez, 3))
# work shirt: short sleeves, a stand collar (the boundary rides up the neck), tucked in
def top_mask(c, nn):
    z = c[:, 2]; x = np.abs(c[:, 0])
    return (z > hip_z - 0.02) & (z < neck_z + 0.022) & (x < sleeve_x)
def top_off(p):
    a = abs(p.x); off = 0.0125
    if a > 0.19: off = 0.0110
    if a > sleeve_x - 0.035: off = 0.0110 + 0.008 * min(1.0, (a - (sleeve_x - 0.035)) / 0.03)       # boxy sleeve opening
    if p.z > neck_z - 0.02: off = 0.0075 + 0.004 * min(1.0, (p.z - (neck_z - 0.02)) / 0.03)          # collar stands off the neck
    return off
top = shell("Gus_Top", top_mask, top_off, smooth_iter=10, solid=0.003)
_bm = bmesh.new(); _bm.from_mesh(top.data); _bm.verts.ensure_lookup_table()
for v in _bm.verts:   # collar top: a clean ring, a touch lower at the front
    if v.is_boundary and v.co.z > neck_z - 0.04 and abs(v.co.x) < 0.14:
        f = min(1.0, max(0.0, (_ny - 0.005 - v.co.y) / 0.050))
        v.co.z = neck_z + 0.024 - 0.020 * f ** 1.2
_bm.to_mesh(top.data); _bm.free(); top.data.update()
# knit sweater vest: V-neck, armholes, ribbed hem at the hip, sits over the belly
vest_hem = pelvis_z - 0.012   # sits over the belt line, like a real sweater vest
arm_x = sh_x - 0.028
def vest_mask(c, nn):
    z = c[:, 2]; x = np.abs(c[:, 0]); y = c[:, 1]
    front = y < _ny - 0.03
    vb = neck_z - 0.115
    vneck = front & (z > vb + 3.4 * x)
    hole = (x > arm_x + 0.004) & (z > neck_z - 0.20)
    return (z > vest_hem) & (z < neck_z - 0.005) & (x < arm_x + 0.016) & ~vneck & ~hole
def vest_off(p):
    off = 0.0215
    if p.z < vest_hem + 0.05: off = 0.0215 + 0.003 * (1 - (p.z - vest_hem) / 0.05)    # rib hem hugs a bit lower
    if p.z > neck_z - 0.06: off = 0.019
    return off
vest = shell("Gus_Vest", vest_mask, vest_off, smooth_iter=10, solid=0.004)
def straighten_hem(o, z_hem, band, wave=0.0025, above=False):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if v.is_boundary and abs(v.co.z - z_hem) < band:
            ang = math.atan2(v.co.y, v.co.x)
            v.co.z = z_hem + wave * math.sin(3 * ang + 0.7)
    bm.to_mesh(o.data); bm.free(); o.data.update()
straighten_hem(vest, vest_hem, 0.03, wave=0.001)
# clean V-neck: snap the ragged front boundary onto the V line (the body rows are uneven)
_vb = neck_z - 0.115
_bm = bmesh.new(); _bm.from_mesh(vest.data); _bm.verts.ensure_lookup_table()
for v in _bm.verts:
    if v.is_boundary and v.co.y < _ny - 0.02 and vest_hem + 0.05 < v.co.z < neck_z + 0.01 and abs(v.co.x) < arm_x - 0.035:
        zl = _vb + 3.4 * abs(v.co.x)
        if abs(v.co.z - zl) < 0.035: v.co.z = zl
_bm.to_mesh(vest.data); _bm.free(); vest.data.update()
# work trousers: to the shoe top, a straight leg, a belted waist (under the vest)
pant_hem = ankle_z + 0.028
def pants_off(p):
    off = 0.016
    k = np.clip((knee_z - p.z) / (knee_z - pant_hem), 0, 1)
    return off + 0.010 * k                                   # straight leg: more ease below the knee
pants = shell("Gus_Pants", lambda c, nn: (c[:, 2] < pelvis_z + 0.10) & (c[:, 2] > pant_hem) & (np.abs(c[:, 0]) < 0.24),
              pants_off, smooth_iter=12, solid=0.003)
straighten_hem(pants, pant_hem, 0.03, wave=0.0015)
straighten_hem(pants, pelvis_z + 0.11, 0.08)
# shoes (shell; s9b lofts real shoes later)
def shoe_off(p):
    return 0.011 if p.z > 0.02 else 0.015
shoes = shell("Gus_Shoes", lambda c, nn: (c[:, 2] < ankle_z + 0.03) & (np.abs(c[:, 0]) < 0.26), shoe_off, smooth_iter=4)
for v in shoes.data.vertices:
    if v.co.z < 0.012: v.co.z = max(v.co.z, 0.0) * 0.3
ears_gi = h.vertex_groups["ears"].index
ear_v = np.array([any(g.group == ears_gi and g.weight > 0.3 for g in v.groups) for v in h.data.vertices])
# skipper's cap: the band sits low at the back, above the brows at the front
cy0 = (yf + yb) / 2
def cap_bottom(y):
    return Ez + 0.040 - 0.050 * np.clip((y - yf) / (yb - yf), 0, 1)
def cap_mask(c, nn):
    return (c[:, 2] > cap_bottom(c[:, 1])) & (c[:, 2] > neck_z + 0.05) & ~ear_v
head_top = float(mesh_co[mesh_co[:, 2] > neck_z, 2].max())
def cap_off(p):
    t = np.clip((p.z - cap_bottom(p.y)) / max(0.01, head_top - cap_bottom(p.y)), 0, 1)
    return 0.0065 + 0.011 * t ** 1.6
cap = shell("Gus_Cap", cap_mask, cap_off, smooth_iter=3, solid=0.003)
# flatten and flare the crown: a soft, slightly forward-tilted flat top
_bm = bmesh.new(); _bm.from_mesh(cap.data); _bm.verts.ensure_lookup_table()
ztop = max(v.co.z for v in _bm.verts)
hc = Vector((0.0, cy0, 0.0))
for v in _bm.verts:
    tilt = -0.012 * (v.co.y - cy0) / ((yb - yf) / 2)          # the front of the crown sits a little higher
    zf = ztop - 0.030 + tilt
    if v.co.z > zf:
        v.co.z = zf + (v.co.z - zf) * 0.15
    up = np.clip((v.co.z - (ztop - 0.07)) / 0.05, 0, 1)
    d = Vector((v.co.x, v.co.y - cy0, 0.0))
    if d.length > 1e-4: v.co += d.normalized() * 0.006 * up       # the top flares out over the band
_bm.to_mesh(cap.data); _bm.free(); cap.data.update()
# band edge: snap to a clean line
_bm = bmesh.new(); _bm.from_mesh(cap.data); _bm.verts.ensure_lookup_table()
edge = [v for v in _bm.verts if v.is_boundary]
for v in edge:
    v.co.z = float(cap_bottom(v.co.y)) - 0.002
_bm.to_mesh(cap.data); _bm.free(); cap.data.update()
cap_edge = [(Vector(v.co)) for v in cap.data.vertices if v.co.z < float(cap_bottom(v.co.y)) + 0.001]
# visor: a stiff half-moon off the front of the band, angled down
def edge_r(a):
    best = None
    for p in cap_edge:
        aa = math.atan2(p.x, -(p.y - cy0))
        if abs(aa - a) < 0.08 and p.y < cy0:
            r = math.hypot(p.x, p.y - cy0)
            best = r if best is None else max(best, r)
    return best
bm = bmesh.new(); rows = []
AS = 28
for i in range(AS + 1):
    a = math.radians(-78 + 156 * i / AS)
    r0 = edge_r(a) or 0.095
    ext = 0.044 * math.cos(a * 1.05) ** 0.8 + 0.005
    z0 = float(cap_bottom(cy0 - r0 * math.cos(a))) + 0.002
    row = []
    for j in range(4):
        r = r0 - 0.002 + ext * j / 3
        row.append(bm.verts.new((r * math.sin(a), cy0 - r * math.cos(a), z0 - 0.40 * (r - r0) - 0.003 * (j / 3) ** 2)))
    rows.append(row)
for i in range(AS):
    for j in range(3):
        bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
me = bpy.data.meshes.new("Gus_CapVisor"); bm.to_mesh(me); bm.free()
visor = bpy.data.objects.new("Gus_CapVisor", me); bpy.context.collection.objects.link(visor)
m = visor.modifiers.new("thick", "SOLIDIFY"); m.thickness = 0.0045; m.offset = 0
# braid above the visor: a thin tube along the band front
pts = []
for i in range(AS + 1):
    a = math.radians(-74 + 148 * i / AS)
    r0 = (edge_r(a) or 0.095) + 0.003
    pts.append(Vector((r0 * math.sin(a), cy0 - r0 * math.cos(a), float(cap_bottom(cy0 - r0 * math.cos(a))) + 0.010)))
cu = bpy.data.curves.new("Gus_CapBraid", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
for k, p in enumerate(pts): sp.points[k].co = (p.x, p.y, p.z, 1)
cu.bevel_depth = 0.0024; cu.bevel_resolution = 2
co_ = bpy.data.objects.new("Gus_CapBraid", cu); bpy.context.collection.objects.link(co_)
bpy.context.view_layer.objects.active = co_; bpy.ops.object.select_all(action="DESELECT"); co_.select_set(True)
bpy.ops.object.convert(target="MESH"); braid = bpy.context.active_object; braid.name = "Gus_CapBraid"
# the one accent: a small antique-brass ship's wheel pin on the front of the crown
fp = min(cap.data.vertices, key=lambda v: v.co.y if abs(v.co.x) < 0.01 and v.co.z > float(cap_bottom(v.co.y)) + 0.025 and v.co.z < float(cap_bottom(v.co.y)) + 0.04 else 9).co
pin_c = Vector((0.0, fp.y - 0.002, fp.z))
bpy.ops.mesh.primitive_torus_add(major_radius=0.0085, minor_radius=0.0013, major_segments=24, minor_segments=6, location=pin_c, rotation=(math.radians(90 - 12), 0, 0))
pin_parts = [bpy.context.active_object]
for k in range(4):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0007, depth=0.024, location=pin_c, rotation=(math.radians(90 - 12), 0, 0))
    o = bpy.context.active_object
    o.rotation_euler = (math.radians(90 - 12), math.radians(45 * k), 0)
    pin_parts.append(o)
bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.0022, location=pin_c)
pin_parts.append(bpy.context.active_object)
bpy.ops.object.select_all(action="DESELECT")
for o in pin_parts: o.select_set(True)
bpy.context.view_layer.objects.active = pin_parts[0]
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
bpy.ops.object.join(); pin = bpy.context.active_object; pin.name = "Gus_CapPin"
# short grey sides and back under the cap (cropped; a tidy barber's taper)
def hair_mask(c, nn):
    z, y, x = c[:, 2], c[:, 1], np.abs(c[:, 0])
    band = cap_bottom(y)
    sides = (y > eyeL_c.y + 0.040) & (z > band - 0.045 - 0.025 * np.clip((y - cy0) / ((yb - yf) / 2), 0, 1)) & (z < band + 0.012)
    return sides & (z > neck_z + 0.02) & ~ear_v
hair = shell("Gus_Hair", hair_mask, 0.0032, smooth_iter=2)
# push-broom mustache: cut from the upper-lip skin, thick at the middle, droops a little past the mouth corners.
# Follows every face shape key (baked by surface deform with the brows below).
lgi = h.vertex_groups["lips"].index
lip_pts = np.array([mesh_co[v.index] for v in h.data.vertices if any(g.group == lgi and g.weight > 0.5 for g in v.groups)])
mc = lip_pts.mean(0); lip_top = float(np.percentile(lip_pts[:, 2], 92)); mouth_w = float(np.abs(lip_pts[:, 0] - mc[0]).max())
print("MOUTH centre", np.round(mc, 3), "lip_top", round(lip_top, 3), "half width", round(mouth_w, 3))
# Built in place (not projected: a Y projection hits the nostril wings first). Mouth line = top of the verts that the
# jaw-open shape moves; the bar runs from just over the upper lip up under the nose, following the lip's front surface.
_kb = h.data.shape_keys.key_blocks; _nv = len(h.data.vertices)
_a = np.empty(_nv * 3, np.float32); _kb["fx_jaw_open"].data.foreach_get("co", _a); _b = np.empty(_nv * 3, np.float32); _kb["Basis"].data.foreach_get("co", _b)
_jd = np.linalg.norm((_a - _b).reshape(-1, 3), axis=1)
_cen = (np.abs(mesh_co[:, 0] - mc[0]) < 0.006) & (nrm[:, 1] < -0.5) & (mesh_co[:, 1] < float(lip_pts[:, 1].min()) + 0.006) & (np.abs(mesh_co[:, 2] - mc[2]) < 0.03)
mouth_line = float(mesh_co[_cen & (_jd > 0.010), 2].max()) if _jd is not None else lip_top - 0.007
mbot, mtop = mouth_line - 0.0010, mouth_line + 0.0165
print("MUSTACHE mouth_line", round(mouth_line, 4), "bottom", round(mbot, 4), "top", round(mtop, 4))
def front_y(x):
    m = (np.abs(mesh_co[:, 0] - x) < 0.004) & (mesh_co[:, 2] > mouth_line + 0.001) & (mesh_co[:, 2] < mouth_line + 0.006) & (nrm[:, 1] < -0.2) & (mesh_co[:, 1] < mc[1] + 0.02)
    return float(mesh_co[m, 1].min()) if m.any() else None
bm = bmesh.new(); NU, NV = 30, 8; grid = []
W2 = mouth_w + 0.009
fys = [front_y(mc[0] + (-1 + 2 * i / NU) * W2) for i in range(NU + 1)]
_last = [f for f in fys if f is not None]
fys = [f if f is not None else max(_last) for f in fys]
_c = fys[NU // 2]
fys = [min(max(f, _c - 0.001), _c + 0.016) for f in fys]          # no spikes from the nostril wings
fys = [float(np.median(fys[max(0, i - 2):i + 3])) for i in range(len(fys))]
print("MUSTACHE front y", [round(f, 4) for f in fys[::5]])
for i in range(NU + 1):
    u = -1 + 2 * i / NU; au = abs(u)
    bot = mbot - 0.011 * max(0.0, au - 0.55) ** 1.4 / 0.45 ** 1.4      # the ends droop past the mouth corners
    tp = mtop - 0.005 * au ** 2
    row = []
    for j in range(NV + 1):
        v = j / NV
        prof = math.sin(math.pi * min(1.0, 0.15 + 0.85 * v)) ** 0.5 * (1 - au ** 2.4)
        y = fys[i] - 0.0010 - 0.0085 * prof + 0.0060 * v ** 1.5        # mound; the top tucks back under the nose
        jag = (0.0016 * math.sin(i * 2.7) * math.sin(i * 1.3 + 0.5)) * (1 - v) ** 3      # ragged bristle line at the bottom
        row.append(bm.verts.new((mc[0] + u * W2, y, bot + jag + v * (tp - bot))))
    grid.append(row)
uvl = bm.loops.layers.uv.new("UVMap")
for i in range(NU):
    for j in range(NV):
        f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        for l in f.loops:
            ii = [r for r in range(NU + 1) if l.vert in grid[r]][0]; l[uvl].uv = (ii / NU, grid[ii].index(l.vert) / NV)
me = bpy.data.meshes.new("Gus_Mustache"); bm.to_mesh(me); bm.free()
mustache = bpy.data.objects.new("Gus_Mustache", me); bpy.context.collection.objects.link(mustache)
print("MUSTACHE verts", len(mustache.data.vertices))
# big steel wristwatch on the left wrist
hand_c = J["joint-l-hand"]; elb_c = J["joint-l-elbow"]
fd = (hand_c - elb_c).normalized()
cord_c = hand_c - fd * 0.034
sl = [Vector(p) for p in mesh_co if abs(np.dot(np.array(p) - np.array(cord_c), np.array(fd))) < 0.004 and (Vector(p) - cord_c).length < 0.08 and p[0] > 0]
fr = float(np.mean([((p - cord_c) - fd * (p - cord_c).dot(fd)).length for p in sl])) if sl else 0.03
print("WRIST radius", round(fr, 4), "slice verts", len(sl))
bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=fr + 0.003, depth=0.018, location=cord_c)
band = bpy.context.active_object; band.name = "Gus_WatchBand"
band.rotation_euler = fd.to_track_quat("Z", "Y").to_euler(); bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
_bm = bmesh.new(); _bm.from_mesh(band.data)
bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if len(f.verts) > 4], context="FACES_ONLY"); _bm.to_mesh(band.data); _bm.free()
m = band.modifiers.new("thick", "SOLIDIFY"); m.thickness = 0.0025; m.offset = 1
# face on the back of the wrist (the outward side of the forearm)
up = Vector((0, 0, 1)) - fd * fd.z; up.normalize()
out = fd.cross(Vector((0, 1, 0))); out = out if out.z > 0 else -out; out.normalize()
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0175, depth=0.008, location=cord_c + out * (fr + 0.006))
wface = bpy.context.active_object; wface.name = "Gus_WatchFace"
wface.rotation_euler = out.to_track_quat("Z", "Y").to_euler(); bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0178, minor_radius=0.0022, major_segments=32, minor_segments=8, location=cord_c + out * (fr + 0.010))
bezel = bpy.context.active_object; bezel.name = "Gus_WatchBezel"
bezel.rotation_euler = out.to_track_quat("Z", "Y").to_euler(); bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
cords = [band, wface, bezel]
