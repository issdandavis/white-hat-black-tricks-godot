"""Render frames of a Jules action (side + 3/4 view, low samples) to check retargets, or a full walk-cycle sequence.
usage: blender -b jules_build_v2.blend --python s11_anim_preview.py -- <action> <frames comma|all> <outdir> [samples] [pct] [view]"""
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
act_name, frames, outdir = a[0], a[1], a[2]
samples = int(a[3]) if len(a) > 3 else 12; pct = int(a[4]) if len(a) > 4 else 40; view = a[5] if len(a) > 5 else "side"
os.makedirs(outdir, exist_ok=True)
sys.argv = [sys.argv[0], "--", "none"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s3_render.py")).read().split("if SHOT ==")[0])
act = bpy.data.actions[PRE.lower() + "_" + act_name]
_board = bpy.data.objects.get(PRE + "_Skateboard")
if _board: _board.hide_render = not act_name.startswith("skate")
for t in rig.animation_data.nla_tracks: t.mute = True
rig.animation_data.action = act
try:
    if act.slots: rig.animation_data.action_slot = act.slots[0]
except Exception: pass
sc = bpy.context.scene; sc.cycles.samples = samples
studio(); floor((0.55, 0.55, 0.57, 1))
n = int(act.frame_range[1])
fl = list(range(1, n + 1)) if frames == "all" else [int(x) for x in frames.split(",")]
cams = {"back34": ((-2.2, 2.8, 1.3), (0, 0, 0.8)), "side": ((3.4, -0.2, 1.0), (0, 0, 0.92)), "34": ((2.4, -2.6, 1.2), (0, 0, 0.92)), "front": ((0.0, -3.6, 1.1), (0, 0, 0.92)), "sidewide": ((7.5, -2.0, 1.3), (0, -2.0, 0.9)), "handr": ((-0.95, -0.75, 1.05), (-0.53, -0.3, 1.02)), "handl": ((0.95, -0.75, 1.05), (0.53, -0.3, 1.02))}
loc, tgt = cams[view]
camera(loc, tgt, lens=50)
sc.render.resolution_x = 800; sc.render.resolution_y = 900; sc.render.resolution_percentage = pct
for f in fl:
    sc.frame_set(f); sc.render.filepath = os.path.join(outdir, f"{act_name}_{view}_{f:03d}.png")
    bpy.ops.render.render(write_still=True); print("WROTE", f)
