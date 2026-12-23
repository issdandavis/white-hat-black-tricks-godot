# ================= fix_p5 part 2 (exec'd from fix_p5.py; shares its globals) =================
TEX = "/tmp/p5/tex"
EC1 = {s: wco(M[P + "_Eye_" + s]).mean(0) for s in ("L", "R")}
ez = float(EC1["L"][2])
hb_ = rig.data.bones["head"]; hy = float((rig.matrix_world @ hb_.head_local).y)
def swap_image(img, path):
    """replace a (packed) glTF image by the file at path, keeping its name so Godot extracts the same file name"""
    nm = img.name; img.name = nm + "_p3old"
    new = bpy.data.images.load(path); new.name = nm; new.colorspace_settings.name = img.colorspace_settings.name
    new.alpha_mode = img.alpha_mode; new.pack(); img.user_remap(new); return new
# ---------------------------------------------------------------- d: clean face albedo (remove mid-frequency mottling / smudges)
# ---------------------------------------------------------------- shared: scalp surface + clump builder
def bvh_world(objs):
    V = []; Fc = []; off = 0
    for o in objs:
        X = wco(o); V += [Vector(p) for p in X]; Fc += [[off + i for i in p.vertices] for p in o.data.polygons]; off += len(X)
    return BVHTree.FromPolygons(V, Fc)
hc = np.array([0.0, hy + 0.004, ez + 0.022])
def hdir(theta_deg, elev_deg):
    t = math.radians(theta_deg); e = math.radians(elev_deg)
    return np.array([math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e)])
def surf(tree, d, far=0.35):
    d = d / np.linalg.norm(d); o = hc + d * far
    hit = tree.ray_cast(Vector(o), Vector(-d))
    if hit[0] is None: return None
    return np.array(hit[0])
def point_at(tree, theta, ztarget):
    lo, hi = -75.0, 88.0
    for _ in range(30):
        m = (lo + hi) / 2; p = surf(tree, hdir(theta, m))
        if p is None: hi = m; continue
        if p[2] < ztarget: lo = m
        else: hi = m
    return (lo + hi) / 2
def sphdir(p):
    d = p - hc; return d / np.linalg.norm(d)
def slerp(a, b, t):
    om = math.acos(max(-1, min(1, float(a @ b))))
    if om < 1e-5: return a
    return (math.sin((1 - t) * om) * a + math.sin(t * om) * b) / math.sin(om)
def smooth1(a, k=2):
    out = a.copy()
    for i in range(len(a)):
        lo, hi = max(0, i - k), min(len(a), i + k + 1); out[i] = a[lo:hi].mean(0)
    return out

class Builder:
    def __init__(s): s.V = []; s.Fc = []; s.UV = []; s.n = 0
    def ribbon(s, path, width, thick, ncross=9, lift=0.0, groove=0.18, inset=0.0012, uoff=0.0):
        """open lens ribbon over the scalp along path (list of (point, outward normal)); width/thick per point"""
        L = len(path); base = len(s.V)
        pts = np.array([p for p, _ in path])
        for i in range(L):
            p, nrm = path[i]
            T = pts[min(i + 1, L - 1)] - pts[max(i - 1, 0)]; T /= np.linalg.norm(T)
            Nn = nrm - T * (nrm @ T); Nn /= np.linalg.norm(Nn); Bn = np.cross(T, Nn)
            for j in range(ncross):
                u = -1 + 2 * j / (ncross - 1)
                h = thick[i] * (1 - u * u) ** 0.7 * (1 - groove * (0.5 + 0.5 * math.cos(3 * math.pi * u))) - inset
                q = p + Nn * (lift + h) + Bn * (u * width[i] / 2)
                s.V.append(q); s.UV.append((uoff + (u + 1) / 2 * 0.1, i / (L - 1)))
        for i in range(L - 1):
            for j in range(ncross - 1):
                a = base + i * ncross + j
                s.Fc.append([a, a + 1, a + 1 + ncross, a + ncross])
        s.n += 1
def append_geo(o, bld, wsrc, uvsrc=None):
    """append builder geometry to mesh object o (no shape keys); skin weights + optional uv from nearest vertex of wsrc"""
    Sw = wco(wsrc); kd2 = KDTree(len(Sw))
    for i, p in enumerate(Sw): kd2.insert(Vector(p), i)
    kd2.balance()
    sw = [[(wsrc.vertex_groups[g.group].name, g.weight) for g in v.groups] for v in wsrc.data.vertices]
    suv = None
    if uvsrc is not None:
        me2 = wsrc.data; uvl = me2.uv_layers.active.data; suv = np.zeros((len(me2.vertices), 2))
        for l in me2.loops: suv[l.vertex_index] = uvl[l.index].uv
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify(); uvl = bm.loops.layers.uv.verify()
    Vl = local(o, np.array(bld.V)); nv = []
    for i, p in enumerate(Vl):
        v = bm.verts.new(Vector(p)); nv.append(v)
        _, j, _ = kd2.find(Vector(bld.V[i]))
        for gname, w in sw[j]:
            if gname not in o.vertex_groups: o.vertex_groups.new(name=gname)
            v[dl][o.vertex_groups[gname].index] = w
    bm.verts.ensure_lookup_table()
    for f in bld.Fc:
        try:
            fc = bm.faces.new([nv[k] for k in f]); fc.smooth = True; fc.material_index = 0
            for lp, k in zip(fc.loops, f):
                if suv is not None:
                    _, j, _ = kd2.find(Vector(bld.V[k])); u0 = suv[j]
                    lp[uvl].uv = (u0[0] + (bld.UV[k][0] % 0.1) * 0.05, u0[1] + bld.UV[k][1] * 0.02)
                else:
                    lp[uvl].uv = bld.UV[k]
        except ValueError:
            pass
    bm.to_mesh(me); bm.free(); me.update()
    return len(bld.V), len(bld.Fc)
def delete_cards(o, keep_fn):
    """delete connected card islands whose centroid fails keep_fn (shape keys preserved via bmesh)"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    X = world(o, keys_of(o)[0]); seen = set(); kill = []; kept = 0; isl = 0; comps = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            u = st.pop(); comp.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen: seen.add(w.index); st.append(w)
        isl += 1; comps.append(comp)
        c = X[[u.index for u in comp]].mean(0)
        if keep_fn(c): kept += 1
        else: kill += comp
    if kept == 0 and comps:   # keep one hidden island so the node and its 38 morph targets survive export
        best = max(comps, key=lambda cc: X[[u.index for u in cc]][:, 2].mean()); ks = set(u.index for u in best)
        kill = [u for u in kill if u.index not in ks]; kept = 1
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(me); bm.free(); me.update()
    return isl, kept

# ---------------------------------------------------------------- b: Jules collar (Pass 4 code, unchanged)
if CH == "jules":
    # ------------------------------------------------------------ c: hoodie neckline: smooth the saw-tooth top edge + rib band
    hood = M["Jules_Hoodie"]; K = keys_of(hood); Xh = world(hood, K[0])
    cyn = float(Xh[(Xh[:, 2] > 1.50) & (np.abs(Xh[:, 0]) < 0.12)][:, 1].mean())
    rad = np.hypot(Xh[:, 0], Xh[:, 1] - cyn); ang = np.arctan2(Xh[:, 0], Xh[:, 1] - cyn)
    band = (Xh[:, 2] > 1.50) & (rad < 0.11)
    NB = 72; tops = []; angs = []; rads = []
    for k in range(NB):
        lo = -math.pi + 2 * math.pi * k / NB; s_ = band & (ang >= lo) & (ang < lo + 2 * math.pi / NB)
        if s_.sum() < 2: continue
        idx = np.where(s_)[0]; j = idx[np.argmax(Xh[idx, 2])]
        tops.append(Xh[j, 2]); angs.append(ang[j]); rads.append(rad[idx].max())
    tops = np.array(tops); angs = np.array(angs); rads = np.array(rads)
    Hh = 3
    def basis_(a): return np.stack([np.ones_like(a)] + [f(k * a) for k in range(1, Hh + 1) for f in (np.cos, np.sin)], -1)
    cz_ = np.linalg.lstsq(basis_(angs), tops, rcond=None)[0]; cr_ = np.linalg.lstsq(basis_(angs), rads, rcond=None)[0]
    rep["collar_top_jag_mm_before"] = float(np.abs(basis_(angs) @ cz_ - tops).max() * 1000)
    rim = basis_(ang[band]) @ cz_ - 0.0015      # smooth rim height per vertex angle
    zb = Xh[band, 2]; lo_ = rim - 0.014
    # compress everything above (rim - 14 mm) into [rim - 14 mm, rim]: the top edge becomes the smooth fitted curve
    m_ = zb > lo_; zn = zb.copy()
    top_local = np.maximum(zb, rim)
    for k_ in range(1):
        pass
    # per-vertex: map [lo_, zmax_bin] -> [lo_, rim]
    zmax = np.zeros_like(zb)
    bins = ((ang[band] + math.pi) / (2 * math.pi) * NB).astype(int) % NB
    for k in range(NB):
        s_ = bins == k
        if s_.any(): zmax[s_] = zb[s_].max()
    span = np.maximum(zmax - lo_, 1e-6)
    zn[m_] = lo_[m_] + (zb[m_] - lo_[m_]) / span[m_] * (rim[m_] - lo_[m_])
    Xh2 = Xh.copy(); Xb = Xh2[band]; Xb[:, 2] = zn; Xh2[band] = Xb
    put_keys(hood, [local(hood, Xh2)])
    # rib band: a rolled ribbed tube along the fitted rim (outer radius), covering the edge
    NS = 144; bldc = Builder(); NC = 10
    for i in range(NS):
        a = -math.pi + 2 * math.pi * i / NS; bv_ = basis_(np.array([a]))[0]
        r = float(bv_ @ cr_); zz = float(bv_ @ cz_) - 0.0035
        out = np.array([math.sin(a), math.cos(a), 0.0]); p = np.array([0.0, cyn, zz]) + out * r
        for j in range(NC):
            q = 2 * math.pi * j / NC
            bldc.V.append(p + out * (-0.0010 + 0.0040 * math.cos(q)) + np.array([0, 0, 0.0052 * math.sin(q)]))
            bldc.UV.append((j / NC * 0.1, i / NS))
    for i in range(NS):
        for j in range(NC):
            a = i * NC + j; b = i * NC + (j + 1) % NC; a2 = ((i + 1) % NS) * NC + j; b2 = ((i + 1) % NS) * NC + (j + 1) % NC
            bldc.Fc.append([a, a2, b2, b])
    nv, nf = append_geo(hood, bldc, hood, uvsrc=True)
    rep["collar"] = {"band_verts_smoothed": int(m_.sum()), "rib_verts": nv, "rib_faces": nf, "fourier_harmonics": Hh}
    # tee collar: it floated 3 cm above the hoodie, inside the jaw. Seat it as a thin band hugging the neck just above the rim
    tee = M["Jules_TeeCollar"]; Xt = wco(tee); tb = bvh_world([body])
    zc = float(Xt[:, 2].mean()); front_rim = float(basis_(np.array([math.pi]))[0] @ cz_)
    Xn = Xt.copy(); Xn[:, 2] = front_rim - 0.016 + (Xt[:, 2] - zc) * 0.55   # sits inside the hoodie neck (the rib band is the visible collar)
    for i, p in enumerate(Xn):
        out = np.array([p[0], p[1] - cyn, 0.0]); out /= max(np.linalg.norm(out), 1e-6)
        h = tb.ray_cast(Vector((0.0, cyn, p[2])) + Vector(out) * 0.2, Vector(-out))
        if h[0] is not None: Xn[i] = np.array(h[0]) + out * 0.0022
    put_keys(tee, [local(tee, Xn)])
    rep["tee_collar"] = {"moved_down_mm": float((zc - Xn[:, 2].mean()) * 1000)}
# ---------------------------------------------------------------- c: textures (face albedo with scalp hair + clean skin, brows)
body = M[P + "_Body"]
fmat = [m for m in body.data.materials if "Face" in m.name][0]
face_img = [nd.image for nd in fmat.node_tree.nodes if nd.type == "TEX_IMAGE" and nd.image is not None and "albedo" in nd.image.name.lower()][0]
face_img = swap_image(face_img, os.path.join(TEX, CH + "_face_albedo.png"))
for im in [im for im in bpy.data.images if "brow" in im.name.lower() and "strand" not in im.name.lower() and not im.name.endswith("_p3old")]:
    swap_image(im, os.path.join(TEX, CH + "_brow_rgba.png")); rep.setdefault("textures", []).append(im.name)
rep.setdefault("textures", []).append(face_img.name)
if CH == "mara":   # bun: same hair colour as the painted scalp (its texture was near-black)
    for im in [im for im in bpy.data.images if im.name.lower() in ("mara_hair_albedo",)]:
        w_, h_ = im.size; px = np.array(im.pixels[:], dtype=np.float64).reshape(h_, w_, 4)
        mean = px[..., :3].reshape(-1, 3).mean(0); target = np.array([0.080, 0.054, 0.040]) * 1.1   # same space as the painted scalp base
        lin = px[..., :3]; gain = np.clip(target / np.maximum(lin.reshape(-1, 3).mean(0), 1e-4), 0.5, 8.0)
        px[..., :3] = np.clip(lin * gain, 0, 1)
        pth = os.path.join(TEX, im.name + ".png"); tmp = bpy.data.images.new("p5tmp", w_, h_, alpha=True); tmp.pixels[:] = px.ravel().astype(np.float32)
        tmp.filepath_raw = pth; tmp.file_format = "PNG"; tmp.save(); bpy.data.images.remove(tmp); swap_image(im, pth)
        rep["bun_gain"] = gain.tolist()
# ---------------------------------------------------------------- d: hair shell (replaces the jagged cards)
HV = np.load("/tmp/p5/hairv_%s.npz" % CH)
BD = np.load("/tmp/p5/bd_%s.npz" % CH)
Bw = wco(body); kdP = kd_of(BD["co"])
mapi = np.array([kdP.find(Vector(p))[1] for p in Bw]); mapd = np.array([kdP.find(Vector(p))[2] for p in Bw])
dens = HV["dens"][mapi]; flow = HV["flow"][mapi]
rep["hair_map_max_mm"] = float(mapd.max() * 1000)
me = body.data; n = len(me.vertices)
nrm = np.empty(n * 3, np.float32); me.vertices.foreach_get("normal", nrm); nrm = nrm.reshape(-1, 3) @ np.array(body.matrix_world)[:3, :3].T
nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
fmi = [i for i, m in enumerate(me.materials) if "Face" in m.name][0]
sel = dens > 0.45
faces = [p for p in me.polygons if p.material_index == fmi and all(sel[v] for v in p.vertices)]
z = Bw[:, 2]
if CH == "mara":
    th_ = 0.0026 + 0.0022 * ss(ez + 0.04, ez + 0.11, z) + 0.0012 * ss(-0.02, -0.06, -(Bw[:, 1] - hy))
else:
    th_ = np.full(n, 0.0055)
thick = th_ * ss(0.45, 0.95, dens) + 0.00025
if CH == "jules":   # stay inside the cap (1.2 mm clearance)
    capt = bvh_world([M["Jules_Cap"], M["Jules_CapBrim"]])
    for i in np.where(sel)[0]:
        h = capt.ray_cast(Vector(Bw[i] + nrm[i] * 0.0002), Vector(nrm[i]), 0.02)
        if h[0] is not None: thick[i] = min(thick[i], max(0.00025, h[3] - 0.0012))
vids = sorted(set(v for p in faces for v in p.vertices)); remap = {v: i for i, v in enumerate(vids)}
KBk = keys_of(body); mwi = np.linalg.inv(np.array(body.matrix_world)[:3, :3])
off_loc = (nrm * thick[:, None]) @ mwi.T
sh_me = bpy.data.meshes.new(P + "_HairShellP5")
sh_me.from_pydata([tuple(KBk[0][v] + off_loc[v]) for v in vids], [], [[remap[v] for v in p.vertices] for p in faces])
uvsrc = me.uv_layers.active.data; uvn = me.uv_layers.active.name
sh_me.uv_layers.new(name=uvn); uvd = sh_me.uv_layers[uvn].data
li = 0
for p in faces:
    for l in p.loop_indices:
        uvd[li].uv = uvsrc[l].uv; li += 1
ca = sh_me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
fl_loc = flow @ mwi.T
for v in vids:
    f_ = fl_loc[v]; ca.data[remap[v]].color = (0.5 + 0.5 * f_[0], 0.5 + 0.5 * f_[1], 0.5 + 0.5 * f_[2], float(dens[v]))
for p in sh_me.polygons: p.use_smooth = True
shell_o = bpy.data.objects.new(P + "_HairShellP5", sh_me); bpy.context.scene.collection.objects.link(shell_o)
shell_o.matrix_world = body.matrix_world.copy()
for g in body.vertex_groups: shell_o.vertex_groups.new(name=g.name)
for v in vids:
    for g in me.vertices[v].groups:
        shell_o.vertex_groups[body.vertex_groups[g.group].name].add([remap[v]], g.weight, "REPLACE")
mat = bpy.data.materials.new(P + "_HairP5"); mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]; tx = mat.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = face_img
mat.node_tree.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.6
sh_me.materials.append(mat)
# host: the HairCards node (keeps its name, its skin and its 38 morph targets)
host = M[P + "_HairCards"]
hm = host.data; bm = bmesh.new(); bm.from_mesh(hm); bmesh.ops.delete(bm, geom=list(bm.verts), context="VERTS"); bm.to_mesh(hm); bm.free(); hm.update()
for o in bpy.context.selected_objects: o.select_set(False)
shell_o.select_set(True); host.select_set(True); bpy.context.view_layer.objects.active = host
bpy.ops.object.join()
host = bpy.context.view_layer.objects.active
# morphs: every key = the skin's key + the same normal offset (so the hairline rides the forehead in brow raises)
hk = host.data.shape_keys.key_blocks; nh = len(host.data.vertices)
assert nh == len(vids), (nh, len(vids))
mwh = np.array(host.matrix_world); mwb = np.array(body.matrix_world)
for kb, Kb in zip(hk, KBk):
    Xw = (Kb[vids] @ mwb[:3, :3].T + mwb[:3, 3]) + nrm[vids] * thick[vids][:, None]
    kb.data.foreach_set("co", local(host, Xw).astype(np.float32).ravel())
host.data.vertices.foreach_set("co", np.array([kb_.co for kb_ in hk[0].data]).astype(np.float32).ravel()); host.data.update()
# drop the now-unused card material slot(s)
for i in reversed(range(len(host.data.materials))):
    if not host.data.materials[i] or "HairP5" not in host.data.materials[i].name:
        host.active_material_index = i; bpy.ops.object.material_slot_remove({"object": host}) if False else None
rep["hair_shell"] = {"verts": nh, "faces": len(faces), "thick_max_mm": float(thick[vids].max() * 1000), "host": host.name}
# old solid shell (pass 3) -> one tiny hidden face inside the skull (node kept)
old = M[P + "_Hair"]; bm = bmesh.new(); bm.from_mesh(old.data); bm.faces.ensure_lookup_table()
keepf = bm.faces[0]; kill = [f for f in bm.faces if f is not keepf]
bmesh.ops.delete(bm, geom=kill, context="FACES_ONLY")
loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context="VERTS")
inside = Vector(local(old, np.array([[0.0, hy, ez + 0.02]]))[0])
for v in bm.verts: v.co = inside + (v.co - inside) * 0.001
bm.to_mesh(old.data); bm.free(); old.data.update()
rep["old_shell"] = "reduced to 1 hidden face"
