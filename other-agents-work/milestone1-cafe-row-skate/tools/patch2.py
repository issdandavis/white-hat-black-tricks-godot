
p="/workspace/milestone1-cafe-row-skate/scripts/build_cafe_row_assets.py"
s=open(p).read()
old = """    M['steel'] = pbr_mat("M_GalvanizedSteel", "metal_steel", tint=(0.95, 0.97, 1.0), rough_mul=0.8, metallic=0.9)"""
new = """    M['steel'] = galv_mat("M_GalvanizedSteel")"""
assert old in s; s = s.replace(old, new)
helper = '''
def galv_mat(name):
    """Galvanized steel: light zinc-gray, metal_steel normal/roughness for subtle spangle."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.62, 0.65, 0.68, 1.0)
    r = nt.nodes.new("ShaderNodeTexImage"); r.image = img(os.path.join(TEX, "metal_steel_roughness.jpg"), True)
    rm = nt.nodes.new("ShaderNodeMath"); rm.operation = 'MULTIPLY_ADD'
    rm.inputs[1].default_value = 0.25; rm.inputs[2].default_value = 0.26
    nt.links.new(r.outputs["Color"], rm.inputs[0])
    nt.links.new(rm.outputs[0], bsdf.inputs["Roughness"])
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(os.path.join(TEX, "metal_steel_normal_gl.jpg"), True)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.25
    nt.links.new(n.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.85
    return m

def flat_mat('''
s = s.replace("\ndef flat_mat(", helper, 1)
# signpost: mount plaques on alternating faces of the post so the post never crosses the text
old = """        ("Skatepark", M['sg1'], 1.62, 180.0),   # pointing left
        ("CafeRow", M['sg2'], 2.00, 90.0),
        ("Campus", M['sg3'], 2.38, 0.0),"""
new = """        ("Skatepark", M['sg1'], 1.62, 0.0, -1),   # pointing left, mounted on front face (-Y)
        ("CafeRow", M['sg2'], 2.00, 35.0, 1),     # pointing right, mounted on back face, angled 35 deg
        ("Campus", M['sg3'], 2.38, -30.0, -1),    # pointing up, mounted on front face, angled -30 deg"""
assert old in s; s = s.replace(old, new)
old = """    for nm, mat, zc, yaw_deg in plaques:
        yaw = math.radians(yaw_deg)
        Rz = Matrix.Rotation(yaw, 4, 'Z')
        # cedar backing board
        box(f"Sign_Plaque{nm}_Board", (PW, PT, PH), tuple(Rz @ Vector((0, 0, zc))), M['cedar'], rot=Rz, bevel=0.006)"""
new = """    for nm, mat, zc, yaw_deg, face_side in plaques:
        yaw = math.radians(yaw_deg)
        Rz = Matrix.Rotation(yaw, 4, 'Z')
        off = Rz @ Vector((0, face_side * (0.06 + PT / 2 - 0.004), zc))
        Mnt = Rz @ Matrix.Translation((0, face_side * (0.06 + PT / 2 - 0.004), zc))
        # cedar backing board
        box(f"Sign_Plaque{nm}_Board", (PW, PT, PH), tuple(off), M['cedar'], rot=Rz, bevel=0.006)"""
assert old in s; s = s.replace(old, new)
old = """            bmesh.ops.transform(bm, matrix=Rz @ Matrix.Translation((0, 0, zc)), verts=bm.verts)"""
assert old in s; s = s.replace(old, """            bmesh.ops.transform(bm, matrix=Mnt, verts=bm.verts)""")
old = """        box(f"Sign_Bracket{nm}", (0.14, 0.14, 0.03), (0, 0, zc), M['steel'])"""
assert old in s
s = s.replace(old, """        # steel mounting straps: two vertical bands behind the board, plus bolts
        for bx in (-0.36, 0.36):
            sp = Rz @ Vector((bx, face_side * (0.06 + PT + 0.004), zc))
            box(f"Sign_Strap{nm}_{bx}", (0.035, 0.008, PH + 0.03), tuple(sp), M['steel'], rot=Rz)
        collar_z = zc""")
open(p,"w").write(s)
print("ok")
