# apply cfg clavicle offsets (cfg['clav']) then run pose_tips logic
import bpy, sys, json, math, runpy
from mathutils import Quaternion
a=sys.argv[sys.argv.index('--')+1:]
cfg=json.load(open(a[4]))
import types
