import json, struct, sys, os
import numpy as np
def load(p):
    b=open(p,'rb').read()
    ln=struct.unpack('<I',b[12:16])[0]
    return json.loads(b[20:20+ln])
for p in sys.argv[1:]:
    g=load(p)
    mn=np.array([1e9]*3); mx=-mn
    tris=0
    for m in g['meshes']:
        for pr in m['primitives']:
            a=g['accessors'][pr['attributes']['POSITION']]
            mn=np.minimum(mn,a['min']); mx=np.maximum(mx,a['max'])
            tris+=g['accessors'][pr['indices']]['count']//3
    imgs=[(i.get('name'),i.get('mimeType')) for i in g.get('images',[])]
    print(os.path.basename(p), 'min',np.round(mn,3),'max',np.round(mx,3),'size',np.round(mx-mn,3),'tris',tris,'mats',[m['name'] for m in g.get('materials',[])])
