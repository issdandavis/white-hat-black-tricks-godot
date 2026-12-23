import json,struct,glob,os,hashlib
for p in ['assets/characters/jules/jules.glb','assets/characters/mara/mara.glb','assets/characters/theo/theo.glb']:
    b=open(p,'rb').read()
    clen=struct.unpack('<I',b[12:16])[0]
    j=json.loads(b[20:20+clen])
    off=20+clen; blen=struct.unpack('<I',b[off:off+4])[0]; bin_=b[off+8:off+8+blen]
    bvs=j['bufferViews']
    d=os.path.dirname(p)
    side={hashlib.md5(open(os.path.join(d,f),'rb').read()).hexdigest():f for f in os.listdir(d) if f.endswith('.png')}
    match=0; tot=0
    names=[]
    for im in j.get('images',[]):
        bv=bvs[im['bufferView']]; data=bin_[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
        h=hashlib.md5(data).hexdigest(); tot+=1
        if h in side: match+=1
        names.append((im.get('name'), len(data), side.get(h)))
    print(p, 'embedded', tot, 'identical sibling png', match)
    for n in names: print('   ', n)
