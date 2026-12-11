"""Materials for 3D Jules (Cycles, procedural). Colours come from ART_DIRECTION section 5."""
import bpy, math
import numpy as np

def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple([(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1.0])

def make_eye_texture(path, W=1024, H=512):
    u = (np.arange(W) + 0.5) / W
    v = (np.arange(H) + 0.5) / H
    U, Vv = np.meshgrid(u, v)
    phi = (1 - Vv) * 180.0              # degrees from the front pole
    th = U * 2 * np.pi
    rng = np.random.default_rng(4)
    # radial iris fibres: sum of sines over the angle, varying with radius
    fib = np.zeros_like(U)
    for k in range(1, 40):
        fib += np.sin(th * k * 3 + rng.uniform(0, 6.28) + phi * 0.15 * rng.uniform(-1, 1)) / (k ** 0.6)
    fib = (fib - fib.min()) / (fib.max() - fib.min())
    sclera = np.stack([0.86, 0.82, 0.78], -1) * np.ones(U.shape + (3,))
    pink = np.clip((phi - 55) / 60, 0, 1)[..., None]
    sclera = sclera * (1 - 0.25 * pink) + np.array([0.75, 0.45, 0.42]) * 0.25 * pink
    iris_dark = np.array([0.075, 0.035, 0.018]); iris_mid = np.array([0.20, 0.10, 0.045]); amber = np.array([0.36, 0.20, 0.07])
    t = np.clip((phi - 9.5) / (28 - 9.5), 0, 1)[..., None]
    iris = iris_mid * (0.55 + 0.7 * fib[..., None])
    collar = np.exp(-((phi - 13.5) / 2.6) ** 2)[..., None]
    iris = iris * (1 - collar * 0.6) + amber * collar * 0.6 * (0.6 + 0.6 * fib[..., None])
    limbal = np.clip((phi - 24) / 4.5, 0, 1)[..., None]
    iris = iris * (1 - limbal) + iris_dark * limbal
    col = sclera.copy()
    ir = phi < 29.0
    edge = np.clip((29.5 - phi) / 1.5, 0, 1)[..., None]
    col = col * (1 - edge) + iris * edge
    pup = np.clip((10.0 - phi) / 0.8, 0, 1)[..., None]
    col = col * (1 - pup) + np.array([0.008, 0.007, 0.007]) * pup
    img = bpy.data.images.new("jules_eye_albedo", W, H, alpha=False)
    px = np.concatenate([col, np.ones(U.shape + (1,))], -1).astype(np.float32)
    img.pixels.foreach_set(px.ravel())  # Blender rows go bottom->top, v already bottom->top
    img.filepath_raw = path; img.file_format = "PNG"; img.colorspace_settings.name = "Linear Rec.709"
    img.save()
    img.colorspace_settings.name = "sRGB" if False else "Linear Rec.709"
    return img

class NB:
    def __init__(self, name):
        self.m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.nt.nodes.clear()
        self.out = self.n("ShaderNodeOutputMaterial", (900, 0))
        self.bsdf = self.n("ShaderNodeBsdfPrincipled", (500, 0))
        self.link(self.bsdf, 0, self.out, 0)
        self.x = 0
    def n(self, t, loc=(0, 0), **kw):
        node = self.nt.nodes.new(t); node.location = loc
        for k, v in kw.items():
            setattr(node, k, v)
        return node
    def link(self, a, ao, b, bi):
        self.nt.links.new(a.outputs[ao], b.inputs[bi])
    def set(self, **kw):
        for k, v in kw.items():
            self.bsdf.inputs[k.replace("_", " ")].default_value = v
    def noise(self, scale, detail=4, coord="Object", loc=(-600, 0)):
        tc = self.n("ShaderNodeTexCoord", (loc[0] - 200, loc[1]))
        nz = self.n("ShaderNodeTexNoise", loc)
        nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
        self.link(tc, coord, nz, "Vector")
        return nz
    def bump(self, height_out, strength, distance=0.001, prev=None, loc=(200, -300)):
        b = self.n("ShaderNodeBump", loc)
        b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = distance
        self.nt.links.new(height_out, b.inputs["Height"])
        if prev is not None:
            self.nt.links.new(prev, b.inputs["Normal"])
        return b
    def color_var(self, base, alt, scale, amount=1.0, loc=(-200, 200)):
        nz = self.noise(scale, 3, loc=(loc[0] - 300, loc[1]))
        mix = self.n("ShaderNodeMix", loc); mix.data_type = "RGBA"
        mix.inputs["Factor"].default_value = amount
        mr = self.n("ShaderNodeMapRange", (loc[0] - 150, loc[1] - 150))
        mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.65
        self.link(nz, "Fac", mr, "Value")
        mix.inputs[6].default_value = base; mix.inputs[7].default_value = alt
        self.link(mr, "Result", mix, "Factor")
        return mix

def attr(nb, name, loc):
    a = nb.n("ShaderNodeAttribute", loc); a.attribute_name = name; return a

def skin(name="Jules_Skin", base_hex="#9E6B4D", dark_hex="#835439", lips_hex="#6A3A32", ears_hex="#9A5844"):
    nb = NB(name)
    base = lin(base_hex)
    darker = lin(dark_hex)
    c = nb.color_var(base, darker, 35, loc=(-500, 300))
    # lips and ears warmer
    lips = attr(nb, "lips", (-500, 520))
    mix = nb.n("ShaderNodeMix", (-200, 400)); mix.data_type = "RGBA"
    nb.link(c, 2, mix, 6); mix.inputs[7].default_value = lin(lips_hex)
    lm = nb.n("ShaderNodeMath", (-350, 520)); lm.operation = "MULTIPLY"; lm.inputs[1].default_value = 0.85
    nb.link(lips, "Fac", lm, 0); nb.link(lm, 0, mix, "Factor")
    ears = attr(nb, "ears", (-500, 700))
    mix2 = nb.n("ShaderNodeMix", (0, 450)); mix2.data_type = "RGBA"
    nb.link(mix, 2, mix2, 6); mix2.inputs[7].default_value = lin(ears_hex)
    em = nb.n("ShaderNodeMath", (-150, 650)); em.operation = "MULTIPLY"; em.inputs[1].default_value = 0.35
    nb.link(ears, "Fac", em, 0); nb.link(em, 0, mix2, "Factor")
    nb.link(mix2, 2, nb.bsdf, "Base Color")
    # roughness variation
    rn = nb.noise(60, 2, loc=(-500, -100))
    rr = nb.n("ShaderNodeMapRange", (-250, -100))
    rr.inputs["To Min"].default_value = 0.36; rr.inputs["To Max"].default_value = 0.52
    nb.link(rn, "Fac", rr, "Value")
    rmix = nb.n("ShaderNodeMath", (-50, -100)); rmix.operation = "SUBTRACT"
    nb.link(rr, "Result", rmix, 0)
    lm2 = nb.n("ShaderNodeMath", (-200, -250)); lm2.operation = "MULTIPLY"; lm2.inputs[1].default_value = 0.04
    nb.link(lips, "Fac", lm2, 0); nb.link(lm2, 0, rmix, 1)
    nb.link(rmix, 0, nb.bsdf, "Roughness")
    # pores + fine wrinkles
    pores = nb.noise(1400, 2, loc=(-500, -450))
    b1 = nb.bump(pores.outputs["Fac"], 0.10, 0.0004, loc=(0, -450))
    fine = nb.noise(220, 5, loc=(-500, -650))
    b2 = nb.bump(fine.outputs["Fac"], 0.08, 0.0006, prev=b1.outputs["Normal"], loc=(200, -550))
    nb.link(b2, "Normal", nb.bsdf, "Normal")
    nb.set(Subsurface_Weight=1.0, Subsurface_Scale=0.0045, Specular_IOR_Level=0.5, IOR=1.4)
    nb.bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.36, 0.20)
    nb.bsdf.subsurface_method = "RANDOM_WALK_SKIN"
    return nb.m

def simple(name, hexcol, rough, bump_scale=0, bump_str=0.0, sheen=0.0, alt=None, alt_scale=20, coat=0.0, metallic=0.0, wave=None):
    nb = NB(name)
    if alt:
        c = nb.color_var(lin(hexcol), lin(alt), alt_scale, loc=(-200, 250))
        nb.link(c, 2, nb.bsdf, "Base Color")
    else:
        nb.set(Base_Color=lin(hexcol))
    nb.set(Roughness=rough, Metallic=metallic)
    if sheen:
        nb.set(Sheen_Weight=sheen * 0.25, Sheen_Roughness=0.5)
        nb.bsdf.inputs['Sheen Tint'].default_value = (0.6, 0.6, 0.65, 1)
    if coat:
        nb.set(Coat_Weight=coat, Coat_Roughness=0.03)
    prev = None
    if wave:
        tc = nb.n("ShaderNodeTexCoord", (-900, -400))
        w = nb.n("ShaderNodeTexWave", (-600, -400)); w.wave_type = "BANDS"; w.bands_direction = wave[1]
        w.inputs["Scale"].default_value = wave[0]; w.inputs["Distortion"].default_value = 1.5; w.inputs["Detail"].default_value = 2
        nb.link(tc, "Object", w, "Vector")
        b = nb.bump(w.outputs["Fac"], wave[2], 0.0005, loc=(0, -400)); prev = b.outputs["Normal"]
    if bump_scale:
        nz = nb.noise(bump_scale, 6, loc=(-600, -650))
        b = nb.bump(nz.outputs["Fac"], bump_str, 0.0006, prev=prev, loc=(200, -600)); prev = b.outputs["Normal"]
    if prev is not None:
        nb.nt.links.new(prev, nb.bsdf.inputs["Normal"])
    return nb.m

def shoes_mat(name="Jules_Shoes", upper_hex="#3B3D42", sole_hex="#ECEAE4"):
    nb = NB(name)
    tc = nb.n("ShaderNodeTexCoord", (-800, 200))
    sep = nb.n("ShaderNodeSeparateXYZ", (-600, 200)); nb.link(tc, "Object", sep, 0)
    lt = nb.n("ShaderNodeMath", (-400, 200)); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.024
    nb.link(sep, "Z", lt, 0)
    mix = nb.n("ShaderNodeMix", (-150, 200)); mix.data_type = "RGBA"
    mix.inputs[6].default_value = lin(upper_hex); mix.inputs[7].default_value = lin(sole_hex)
    nb.link(lt, 0, mix, "Factor"); nb.link(mix, 2, nb.bsdf, "Base Color")
    rm = nb.n("ShaderNodeMapRange", (-150, 0)); rm.inputs["To Min"].default_value = 0.85; rm.inputs["To Max"].default_value = 0.45
    nb.link(lt, 0, rm, "Value"); nb.link(rm, "Result", nb.bsdf, "Roughness")
    nz = nb.noise(500, 6, loc=(-500, -300))
    b = nb.bump(nz.outputs["Fac"], 0.15, 0.0005, loc=(100, -300)); nb.link(b, "Normal", nb.bsdf, "Normal")
    return nb.m

def brow_mat(texdir, name="Jules_Brows", file="jules_brow_rgba.png"):
    import os
    nb = NB(name)
    img = bpy.data.images.load(os.path.join(texdir, file))
    t = nb.n("ShaderNodeTexImage", (-300, 100)); t.image = img
    nb.link(t, "Color", nb.bsdf, "Base Color"); nb.link(t, "Alpha", nb.bsdf, "Alpha")
    nb.set(Roughness=0.6)
    try:
        nb.m.surface_render_method = "DITHERED"
    except Exception:
        pass
    return nb.m

def eye_mat(img, name="Jules_Eye"):
    nb = NB(name)
    t = nb.n("ShaderNodeTexImage", (-300, 100)); t.image = img
    nb.link(t, "Color", nb.bsdf, "Base Color")
    nb.set(Roughness=0.08, Coat_Weight=1.0, Coat_Roughness=0.0, Subsurface_Weight=0.1, Specular_IOR_Level=0.6)
    return nb.m

def cornea_mat(name="Jules_Cornea"):
    nb = NB(name)
    nb.set(Base_Color=(1, 1, 1, 1), Roughness=0.0, Transmission_Weight=1.0, IOR=1.376, Specular_IOR_Level=0.8)
    return nb.m

def mouth_mat(name="Jules_Mouth"):
    nb = NB(name)
    a = attr(nb, "helper-tongue", (-500, 200))
    mix = nb.n("ShaderNodeMix", (-200, 200)); mix.data_type = "RGBA"
    mix.inputs[6].default_value = lin("#E6DFCF"); mix.inputs[7].default_value = lin("#A0524E")
    nb.link(a, "Fac", mix, "Factor"); nb.link(mix, 2, nb.bsdf, "Base Color")
    nb.set(Roughness=0.25, Subsurface_Weight=0.3, Subsurface_Scale=0.002)
    return nb.m

def put(objs, m):
    if not isinstance(objs, (list, tuple)):
        objs = [objs]
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(m)

def assign_all(P, texdir):
    put(P["body"], skin())
    eye_img = bpy.data.images.get("jules_eye_albedo")
    put(P["eyes"], eye_mat(eye_img))
    put(P["cornea"], cornea_mat())
    put(P["mouth"], mouth_mat())
    lm = simple("Jules_Lashes", "#1A120E", 0.6)
    lm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.45
    put(P["lashes"], lm)
    knit = simple("Jules_Hoodie", "#3A3D44", 0.92, bump_scale=900, bump_str=0.12, sheen=0.35, alt="#33363C", alt_scale=8, wave=(260, "Z", 0.06))
    put([P["hoodie"], P["hood"]], knit)
    put(P["strings"], simple("Jules_Drawstring", "#8A8D94", 0.8))
    put(P["collar"], simple("Jules_Tee", "#D9D8D3", 0.9, bump_scale=900, bump_str=0.1, sheen=0.3))
    put(P["jeans"], simple("Jules_Jeans", "#2A3142", 0.85, bump_scale=700, bump_str=0.1, sheen=0.15, alt="#3A4560", alt_scale=6, wave=(420, "DIAGONAL", 0.12)))
    put(P["shoes"], shoes_mat())
    hair = simple("Jules_Hair", "#14110F", 0.7, bump_scale=2600, bump_str=0.25, alt="#262019", alt_scale=900, wave=(1400, "Z", 0.18))
    hair.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.08
    put(P["hair"], hair)
    put(P["brows"], brow_mat(texdir))
    put(P["cap"], simple("Jules_Cap", "#26324A", 0.8, bump_scale=1000, bump_str=0.12, sheen=0.25, alt="#202B40", alt_scale=10, wave=(500, "DIAGONAL", 0.08)))
    put(P["pack"], simple("Jules_Backpack", "#23262B", 0.6, bump_scale=1500, bump_str=0.12, sheen=0.1, wave=(700, "X", 0.06)))
    put(P["zip"], simple("Jules_ZipPull_Coral", "#FF3D6B", 0.35, coat=0.3))
