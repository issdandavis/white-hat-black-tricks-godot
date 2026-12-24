import bpy, sys
from mathutils import Vector
src=open('restview.py').read()
src=src.replace("views = {'palm': palm*0.35, 'dorsal': -palm*0.35, 'palm34': palm*0.25 - acr*0.18 + fwd*0.12, 'side': acr*0.35 + palm*0.05}",
 "c2=(ch2[2]*0.35+ch2[3]*0.65)\n    look=Vector(c2)\n    views = {'nail': -palm*0.16 + fwd*0.02, 'nail34': -palm*0.12 + acr*0.09, 'nailside': acr*0.15 - palm*0.05}")
src=src.replace("c = (h('middle_01_r') + t('middle_03_r'))*0.5", "c = (h('middle_01_r') + t('middle_03_r'))*0.5\n    ch2=[h('middle_01_r'),h('middle_02_r'),h('middle_03_r'),t('middle_03_r')]")
src=src.replace("cd.lens=70","cd.lens=85")
exec(compile(src,'rv','exec'))
