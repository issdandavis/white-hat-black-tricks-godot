import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for side in 'lr':
    HF=HandFrame(arm,side); out={}
    for f in FINGERS:
        ch=HF.chains[f]; out[f]=round(float(sum(np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)))*1000,1)
    print('FLEN', side, out, 'pinky MCP vs middle MCP dz', )
