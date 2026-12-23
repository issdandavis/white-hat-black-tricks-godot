
p="/workspace/milestone1-cafe-row-skate/scripts/build_cafe_row_assets.py"
s=open(p).read()
old = """        ("Skatepark", M['sg1'], 1.62, 0.0, -1),   # pointing left, mounted on front face (-Y)
        ("CafeRow", M['sg2'], 2.00, 35.0, 1),     # pointing right, mounted on back face, angled 35 deg
        ("Campus", M['sg3'], 2.38, -30.0, -1),    # pointing up, mounted on front face, angled -30 deg"""
new = """        ("Skatepark", M['sg1'], 1.62, 0.0, -1),   # pointing left
        ("CafeRow", M['sg2'], 2.00, 0.0, -1),     # pointing right
        ("Campus", M['sg3'], 2.38, 0.0, -1),      # pointing up"""
assert old in s; s = s.replace(old, new)
i0 = s.index("        # steel mounting straps")
i1 = s.index("    export(\"harbor_wayfinding_signpost.glb\")")
s = s[:i0] + """        # galvanized mounting bolts on the board's back side + small steel standoff block to the post
        sb = Rz @ Vector((0, face_side * (0.06 - 0.004 + (0.06 + PT / 2 - 0.004 - 0.06)) * 0 + face_side * 0.028, zc))
        box(f"Sign_Standoff{nm}", (0.08, 0.05, 0.08), tuple(sb), M['steel'])
""" + s[i1:]
open(p,"w").write(s)
print("ok")
