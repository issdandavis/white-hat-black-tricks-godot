
p="/workspace/milestone1-cafe-row-skate/scripts/build_cafe_row_assets.py"
s=open(p).read()
old_prof = """    prof = [(0.0, 0.0), (0.0, 0.030), (0.014, 0.048), (0.014, 0.155), (0.039, 0.180),
            (0.300, 0.180), (0.300, 0.0)]"""
new_prof = """    prof = [(0.0, 0.0), (0.0, 0.030), (-0.014, 0.048), (-0.014, 0.155), (-0.039, 0.180),
            (-0.300, 0.180), (-0.300, 0.0)]"""
assert old_prof in s; s=s.replace(old_prof,new_prof)
old_wax = """    wax = [(0.0015, 0.150), (0.0385, 0.1812), (0.090, 0.1812), (0.090, 0.1790), (0.041, 0.1790), (0.0045, 0.1485)]"""
new_wax = """    wax = [(-0.0015, 0.150), (-0.0385, 0.1812), (-0.090, 0.1812), (-0.090, 0.1790), (-0.041, 0.1790), (-0.0045, 0.1485)]"""
assert old_wax in s; s=s.replace(old_wax,new_wax)
a = 'box("Ledge_MossyStoneBody", (L - 0.02, D - 0.02, body_h), (0, 0, body_h / 2), M[\'stone\'], tile=1.0, bevel=0.012)'
assert a in s
s=s.replace(a, 'obox("Ledge_MossyStoneBody", (L - 0.02, D - 0.02, body_h), (0, 0, body_h / 2), M[\'stone\'], tile=1.0)')
b = 'box("Ledge_ConcreteCoping", (L, D, 0.06), (0, 0, body_h + 0.03), M[\'concrete\'], tile=1.0, bevel=0.012)'
assert b in s
s=s.replace(b, 'obox("Ledge_ConcreteCoping", (L, D, 0.06), (0, 0, body_h + 0.03), M[\'concrete\'], tile=1.0)')
i0 = s.index("    rim_h = 0.05"); i1 = s.index("    # low stylized fern")
new_rim = """    rim_h = 0.05
    soil_top = H - 0.075
    box("Ledge_PlanterSoil", (L - 0.36, D - 0.34, 0.03), (0, 0.0, soil_top - 0.015), M['soil'], tile=0.6)
    rim_z = H - rim_h / 2
    box("Ledge_PlanterRimFront", (L, 0.15, rim_h), (0, -(D / 2 - 0.075), rim_z), M['concrete'])
    box("Ledge_PlanterRimBack", (L, 0.15, rim_h), (0, (D / 2 - 0.075), rim_z), M['concrete'])
    box("Ledge_PlanterRimL", (0.16, D - 0.30, rim_h), (-(L / 2 - 0.08), 0, rim_z), M['concrete'])
    box("Ledge_PlanterRimR", (0.16, D - 0.30, rim_h), ((L / 2 - 0.08), 0, rim_z), M['concrete'])
    for s_, sy in (("F", -1), ("B", 1)):
        box(f"Ledge_RecessWall{s_}", (L - 0.32, 0.012, 0.05), (0, sy * (D / 2 - 0.15), H - 0.05), M['seam'])
"""
s = s[:i0] + new_rim + s[i1:]
s=s.replace("ln = random.uniform(0.16, 0.26)","ln = random.uniform(0.17, 0.27)")
helper = '''
def obox(name, size, center, mat, tile=1.0, ch=0.012):
    """Box with 45-degree chamfered vertical edges and top edge (octagonal footprint)."""
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    fp = [(-sx + ch, -sy), (sx - ch, -sy), (sx, -sy + ch), (sx, sy - ch), (sx - ch, sy), (-sx + ch, sy), (-sx, sy - ch), (-sx, -sy + ch)]
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, -sz)) for x, y in fp]
    top = [bm.verts.new((x, y, sz - ch)) for x, y in fp]
    cap = [bm.verts.new((x * (1 - ch / sx), y * (1 - ch / sy), sz)) for x, y in fp]
    n = len(fp)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
        bm.faces.new((top[i], top[j], cap[j], cap[i]))
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(cap)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return finish(bm, name, mat, tile)

def cyl('''
assert "\ndef cyl(" in s
s=s.replace("\ndef cyl(", helper, 1)
open(p,"w").write(s)
print("patched")
