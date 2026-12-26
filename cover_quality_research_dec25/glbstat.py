
import json,struct,sys,io
for p in sys.argv[1:]:
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; g=json.loads(d[20:20+n])
    bin0=20+n+8
    acc=g['accessors']; tot=0; rows=[]
    for m in g['meshes']:
        t=0;v=0;morph=0;attrs=set()
        for pr in m['primitives']:
            t+= (acc[pr['indices']]['count'] if 'indices' in pr else acc[pr['attributes']['POSITION']]['count'])//3
            v+=acc[pr['attributes']['POSITION']]['count']; morph=max(morph,len(pr.get('targets',[]))); attrs|=set(pr['attributes'])
        tot+=t; rows.append((t,m.get('name'),v,morph))
    rows.sort(reverse=True)
    def grp(k): return sum(r[0] for r in rows if k(r[1]))
    print('\n##',p,'tris',tot,'meshes',len(rows),'mats',len(g.get('materials',[])),'images',len(g.get('images',[])))
    for r in rows[:14]: print('  tris %6d v %6d morphs %d %s'%(r[0],r[2],r[3],r[1]))
    for r in rows[14:]:
        if any(k in r[1] for k in ('Eye','Cap','Hair','Brow','Lash','Mouth','Teeth')): print('  tris %6d v %6d %s'%(r[0],r[2],r[1]))
    imgs=g.get('images',[])
    def tex(i):
        s=g['textures'][i]['source']; return imgs[s].get('name')
    for m in g['materials']:
        pb=m.get('pbrMetallicRoughness',{})
        nm=m.get('name','')
        if any(k in nm for k in ('Skin','Face','Eye','Hair','Cap','Brow','Hoodie','Top','Lash')):
            print('  MAT',nm,'base',tex(pb['baseColorTexture']['index']) if 'baseColorTexture' in pb else pb.get('baseColorFactor'),'mr',tex(pb['metallicRoughnessTexture']['index']) if 'metallicRoughnessTexture' in pb else None,'rough',pb.get('roughnessFactor',1),'nrm',tex(m['normalTexture']['index']) if 'normalTexture' in m else None,'occl','occlusionTexture' in m,'alpha',m.get('alphaMode','OPAQUE'),'ext',list(m.get('extensions',{})))
    bv=g['bufferViews']
    for im in imgs:
        if 'bufferView' in im:
            b=bv[im['bufferView']]; o=bin0+b.get('byteOffset',0); h=d[o:o+24]
            if h[:4]==b'\x89PNG': 
                nm=im.get('name','')
                if any(k in nm for k in ('face','eye','hair','body_','rough')): print('  IMG',nm,'%dx%d'%struct.unpack('>II',h[16:24]),b['byteLength'])
