import bpy, sys
sys.path.append('/workspace/college-hacker-game/art-work/cover_mara_handhair_dec25/scripts')
import hand_hair as H
bpy.ops.wm.open_mainfile(filepath=H.HERE + '/work/dbg.blend')
from hair_build import Frame
F = Frame('Mara')
mode = sys.argv[sys.argv.index('--')+1]
if mode == 'nocap':
    bpy.data.objects['Mara_HandCap'].hide_render = True
if mode == 'nostrands':
    bpy.data.objects['Mara_HandHair'].hide_render = True
if mode == 'caponly':
    bpy.data.objects['Mara_HandHair'].hide_render = True
    bpy.data.objects['Mara_Body'].hide_render = True
H.ARGS[:] = ['samples=12', 'rx=320', 'ry=370']
H.render_views(F, 'dbg_' + mode, ['front'])
