import math
from plib import *
def ellipsoid(name, c, rx, ry, rz, m, seg=12, rings=8, rot=(0, 0, 0)):
    prof = [(0, -1)] + [(math.sin(math.pi * (i / rings)), -math.cos(math.pi * (i / rings))) for i in range(1, rings)] + [(0, 1)]
    ob = lathe(name, [(p[0], p[1]) for p in prof], m, c, seg=seg, rot=rot)
    for v in ob.data.vertices: v.co.x *= rx; v.co.y *= ry; v.co.z *= rz
    ob.data.update(); return ob

