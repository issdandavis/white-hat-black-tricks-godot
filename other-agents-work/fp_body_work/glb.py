import json, struct, sys, hashlib
def load(p):
    b=open(p,'rb').read()
    n=struct.unpack('<I',b[12:16])[0]
    j=json.loads(b[20:20+n])
    off=20+n
    bl=struct.unpack('<I',b[off:off+4])[0]
    return j, b[off+8:off+8+bl]
def acc(j,bin_,i):
    a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]
    return hashlib.md5(bin_[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]).hexdigest()[:8], a['count']
for p in sys.argv[1:]:
    j,bn=load(p)
    print("==",p.split('/')[-1], "nodes",len(j['nodes']),"meshes",len(j['meshes']),"anims",len(j.get('animations',[])), "skins", len(j.get('skins',[])))
    nodes={n.get('name'):n for n in j['nodes']}
    for m in j['meshes']:
        s=[]
        for pr in m['primitives']:
            attrs=pr['attributes']
            s.append((m and [mat.get('name') for mat in [j['materials'][pr['material']]]] if 'material' in pr else '-', acc(j,bn,attrs['POSITION']), sorted(attrs.keys()), len(pr.get('targets',[]))))
        print("  ",m.get('name'), s)
    for mat in j['materials']:
        if 'nail' in mat.get('name','').lower() or 'skin' in mat.get('name','').lower():
            print("   MAT", mat.get('name'), mat.get('pbrMetallicRoughness',{}).get('baseColorFactor'), 'vcol' )
    if j.get('skins'): print("   joints", len(j['skins'][0]['joints']))
