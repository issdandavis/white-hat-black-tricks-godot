
import json,struct,glob,io,sys
from PIL import Image
def stat(p):
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); bin=d[28+n:]
    acc=j['accessors']; tot=0; per={}
    for m in j['meshes']:
        t=0;v=0;attrs=set()
        for pr in m['primitives']:
            t+=acc[pr['indices']]['count']//3; v+=acc[pr['attributes']['POSITION']]['count']; attrs|=set(pr['attributes'])
        per[m.get('name')]=(t,v,sorted(a for a in attrs if a[0] in 'NTC'),len(m['primitives'][0].get('targets',[])));tot+=t
    print(p,'tris',tot,'meshes',len(per),'images',len(j.get('images',[])),'mats',len(j['materials']), j['asset'].get('generator'))
    for k,v in per.items():
        if any(s in k for s in ('Body','Hair','Cap','Eye','Lash','Brow','Mouth','Hoodie','Top')) : print('  ',k,v)
    for im in j.get('images',[]):
        bv=j['bufferViews'][im['bufferView']]; s=Image.open(io.BytesIO(bin[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']])).size
        if any(x in im.get('name','') for x in ('face','eye','hair','cap','body')): print('   img',im.get('name'),s)
    for m in j['materials']:
        if any(x in m['name'] for x in ('Face','Eye','Hair','Lash','Cap','Skin','Cornea')):
            pb=m.get('pbrMetallicRoughness',{}); print('   mat',m['name'],'rough',pb.get('roughnessFactor',1),'mrTex','metallicRoughnessTexture' in pb,'alpha',m.get('alphaMode','OPAQUE'),m.get('alphaCutoff'),'ds',m.get('doubleSided'),'ext',list(m.get('extensions',{})))
for p in sys.argv[1:]: stat(p)
