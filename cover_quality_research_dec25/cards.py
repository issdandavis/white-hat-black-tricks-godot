
import json,struct,numpy as np
from PIL import Image
B='/workspace/college-hacker-game/godot_slice/assets/characters/'
for who in ('jules','mara'):
    d=open(B+who+'/'+who+'.glb','rb').read(); n=struct.unpack('<I',d[12:16])[0]; g=json.loads(d[20:20+n]); b0=20+n+8
    def acc(i):
        a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]
        dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        o=b0+bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride',0) or c*np.dtype(dt).itemsize
        return np.stack([np.frombuffer(d,dt,c,o+k*st) for k in range(a['count'])])
    for node in g['nodes']:
        nm=node.get('name','')
        if 'mesh' not in node: continue
        m=g['meshes'][node['mesh']]
        mats=[g['materials'][p['material']]['name'] for p in m['primitives']]
        tris=sum(g['accessors'][p['indices']]['count']//3 for p in m['primitives'])
        if any('Hair' in x for x in mats) or 'Bun' in nm: print(who,'node',nm,'mesh',m['name'],mats,'tris',tris)
        if 'HairCards' in nm:
            p=m['primitives'][0]; I=acc(p['indices']).ravel(); UV=acc(p['attributes']['TEXCOORD_0'])
            par=list(range(len(UV)))
            def f(x):
                while par[x]!=x: par[x]=par[par[x]]; x=par[x]
                return x
            for t in I.reshape(-1,3):
                for a,c in ((t[0],t[1]),(t[1],t[2])): par[f(a)]=f(c)
            comp={}
            for t in I.reshape(-1,3): comp.setdefault(f(t[0]),[]).append(t)
            T=[len(v) for v in comp.values()]
            al=np.array(Image.open(B+who+'/%s_%s_hair_cards_rgba.png'%(who,who)).convert('RGBA'))[...,3]
            print('  cards',len(comp),'tris/card median',np.median(T),'uv min',UV.min(0).round(2),'max',UV.max(0).round(2))
            v0,v1=UV[:,1].min(),UV[:,1].max()
            h=al.shape[0]
            for k in range(5):
                v=v0+(v1-v0)*k/4; row=min(h-1,max(0,int(v*h)))
                print('   v=%.2f row alpha>0.42 frac %.2f'%(v,(al[row]>107).mean()))
