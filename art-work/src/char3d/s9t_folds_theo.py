"""Theo: cloth folds for the tee (hem, armpits, sleeve openings) and the shorts (hem, crotch whiskers, thigh pull).
A fold coordinate + mask per vertex (mesh attributes fold_s, fold_m) drive a small real displacement and a bump in the cloth material."""
import bpy, bmesh, numpy as np, math
from mathutils import Vector
rig = bpy.data.objects["Theo_Rig"]; RW = rig.matrix_world
def J(name, tail=False):
    b = rig.data.bones[name]; return np.array(RW @ (b.tail_local if tail else b.head_local))
def mesh_world(o):
    mw = np.array(o.matrix_world); n = len(o.data.vertices); a = np.empty(n * 3, np.float32)
    o.data.vertices.foreach_get("co", a); a = a.reshape(n, 3); return a @ mw[:3, :3].T + mw[:3, 3], mw
def normals_world(o):
    n = len(o.data.vertices); a = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("normal", a)
    mw = np.array(o.matrix_world)[:3, :3]; a = a.reshape(n, 3) @ mw.T; return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-9)
def seg_param(P, a, b):
    ax = b - a; L = np.linalg.norm(ax); ax = ax / L
    t = (P - a) @ ax; r = np.linalg.norm((P - a) - np.outer(t, ax), axis=1); return t, r, L
def pseudo_noise(P, k=38.0):
    return (np.sin(P[:, 0] * k * 1.3 + 1.7) + np.sin(P[:, 1] * k * 0.9 + 0.3) + np.sin(P[:, 2] * k * 1.1 + 2.1)) / 3.0
def apply_folds(o, fields, disp=0.0035):
    P, mw = mesh_world(o); N = normals_world(o); n = len(P)
    S = np.zeros(n, np.float32); M = np.zeros(n, np.float32)
    for (s, m, f) in fields:
        take = m > M; S[take] = (s * f)[take]; M[take] = m[take]
    h = np.sin(2 * math.pi * S + pseudo_noise(P) * 2.2) * M
    Pn = P + N * (h * disp)[:, None]
    Rinv = np.linalg.inv(mw[:3, :3]); loc = (Pn - mw[:3, 3]) @ Rinv.T
    o.data.vertices.foreach_set("co", loc.astype(np.float32).ravel())
    for nm, arr in (("fold_s", S), ("fold_m", M)):
        if nm in o.data.attributes: o.data.attributes.remove(o.data.attributes[nm])
        at = o.data.attributes.new(nm, "FLOAT", "POINT"); at.data.foreach_set("value", arr.astype(np.float32))
    o.data.update(); print("FOLDS", o.name, "verts with folds", int((M > 0.1).sum()))
def fold_bump(matname, strength=0.55, dist=0.006):
    m = bpy.data.materials[matname]; nt = m.node_tree; N = nt.nodes; L = nt.links
    P = [x for x in N if x.type == "BSDF_PRINCIPLED"][0]
    prev = P.inputs["Normal"].links[0].from_socket if P.inputs["Normal"].is_linked else None
    a_s = N.new("ShaderNodeAttribute"); a_s.attribute_name = "fold_s"
    a_m = N.new("ShaderNodeAttribute"); a_m.attribute_name = "fold_m"
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 3.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    def math_(op, a, b):
        x = N.new("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L.new(v, x.inputs[i])
        return x.outputs[0]
    ph = math_("ADD", math_("MULTIPLY", a_s.outputs["Fac"], 2 * math.pi), math_("MULTIPLY", nz.outputs["Fac"], 7.0))
    h = math_("MULTIPLY", math_("SINE", ph, 0.0), a_m.outputs["Fac"])
    # sharpen ridges a little: folds are rounded on top, creased in the valleys
    h = math_("SUBTRACT", math_("POWER", math_("ADD", math_("MULTIPLY", h, 0.5), 0.5), 0.7), 0.5)
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = dist
    L.new(h, bp.inputs["Height"])
    if prev: L.new(prev, bp.inputs["Normal"])
    L.new(bp.outputs["Normal"], P.inputs["Normal"]); print("FOLD BUMP", matname)

# ---------------- tee ----------------
tee = bpy.data.objects["Theo_Top"]; P, _ = mesh_world(tee)
fields = []
hem_z = P[:, 2][np.abs(P[:, 0]) < 0.15].min()
m_hem = np.exp(-((P[:, 2] - (hem_z + 0.06)) / 0.05) ** 2) * (np.abs(P[:, 0]) < 0.24)
fields.append((P[:, 2] * 1.0 + 0.9 * np.abs(P[:, 0]), m_hem, 24.0))
apply_folds(tee, fields, 0.0028)
# ---------------- shorts ----------------
sh = bpy.data.objects["Theo_Pants"]; P, _ = mesh_world(sh); fields = []
for s_ in ("l", "r"):
    hip, kn = J("thigh_" + s_), J("calf_" + s_)
    side = np.sign(P[:, 0]) == (1 if s_ == "l" else -1)
    t1, r1, L1 = seg_param(P, hip, kn)
    m_hm = np.exp(-((t1 - (t1[side].max() - 0.02)) / 0.05) ** 2) * side
    m_cr = np.exp(-((t1 - 0.06) / 0.05) ** 2) * side * 0.6
    fields += [(t1, m_hm * 0.7, 30.0), (t1 + 0.3 * np.abs(P[:, 0]), m_cr, 24.0)]
apply_folds(sh, fields, 0.0035)
fold_bump("Theo_Top", 0.35, 0.006); fold_bump("Theo_Pants", 0.5, 0.006)
bpy.ops.wm.save_mainfile()
