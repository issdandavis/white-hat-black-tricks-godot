import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
exec(open('viewang.py').read().split('def bh')[0].split('A_ = sys.argv')[0])
