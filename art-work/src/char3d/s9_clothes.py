"""v2 step 3: cloth folds (elbows, sleeve cuffs, hoodie hem, knees, jean stacks at the ankle) and new shoes.
Folds: a fold coordinate + mask per vertex (mesh attributes 'fold_s', 'fold_m'), used by
  (a) a small real displacement of the mesh (silhouette), and
  (b) a bump in the cloth material, which the export bakes into the normal map.
Shoes: a lofted plain skate-shoe upper on the existing cupsole footprint, replacing the shrink-wrapped one."""
import bpy, bmesh, numpy as np, math
from mathutils import Vector
rig = bpy.data.objects["Jules_Rig"]; RW = rig.matrix_world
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
# ---------------- hoodie ----------------
hood = bpy.data.objects["Jules_Hoodie"]; P, _ = mesh_world(hood)
fields = []
for s in ("l", "r"):
    sh, el, wr = J("upperarm_" + s), J("lowerarm_" + s), J("hand_" + s)
    t1, r1, L1 = seg_param(P, sh, el); t2, r2, L2 = seg_param(P, el, wr)
    arm = (np.abs(P[:, 0]) > 0.16) & (np.sign(P[:, 0]) == (1 if s == "l" else -1))
    along = np.where(t2 > 0, L1 + t2, t1)                      # metres along the arm from the shoulder
    m_el = np.exp(-((along - L1) / 0.075) ** 2) * arm           # elbow folds
    m_cf = np.exp(-((along - (L1 + L2 - 0.03)) / 0.05) ** 2) * arm * 0.9  # cuff bunching
    fields += [(along, m_el, 22.0), (along, m_cf, 30.0)]
hem_z = P[:, 2][np.abs(P[:, 0]) < 0.15].min()
m_hem = np.exp(-((P[:, 2] - (hem_z + 0.05)) / 0.045) ** 2) * (np.abs(P[:, 0]) < 0.2)
fields.append((P[:, 2] + 0.15 * np.abs(P[:, 0]), m_hem, 26.0))
apply_folds(hood, fields, 0.004)
# ---------------- jeans ----------------
jn = bpy.data.objects["Jules_Jeans"]; P, _ = mesh_world(jn); fields = []
for s in ("l", "r"):
    hip, kn, an = J("thigh_" + s), J("calf_" + s), J("foot_" + s)
    side = np.sign(P[:, 0]) == (1 if s == "l" else -1)
    t1, r1, L1 = seg_param(P, hip, kn); t2, r2, L2 = seg_param(P, kn, an)
    along = np.where(t2 > 0, L1 + t2, t1)
    m_kn = np.exp(-((along - L1) / 0.08) ** 2) * side * 0.8
    m_an = np.exp(-((along - (L1 + L2 - 0.035)) / 0.06) ** 2) * side          # stacking over the shoe
    m_cr = np.exp(-((along - 0.09) / 0.05) ** 2) * side * 0.5                  # hip/crotch whiskers
    fields += [(along, m_kn, 20.0), (along, m_an, 28.0), (along + 0.3 * np.abs(P[:, 0]), m_cr, 24.0)]
apply_folds(jn, fields, 0.0035)
fold_bump("Jules_Hoodie", 0.6, 0.007); fold_bump("Jules_Jeans", 0.5, 0.006)
bpy.ops.wm.save_mainfile()
