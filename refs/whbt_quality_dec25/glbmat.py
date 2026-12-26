
import json,struct,sys
for p in sys.argv[1:]:
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n])
    print(p)
    mats=j['materials']
    for m in mats:
        if any(x in m['name'] for x in ('Cap','Face','Skin','Eye','Hair','Lash','Brow')): print('  ',m['name'],json.dumps({k:v for k,v in m.items() if k!='name'}))
    for me in j['meshes']:
        if any(x in (me.get('name') or '') for x in ('Cap','Hair','Eye','Sphere','Cylinder','Body')) or True:
            names=[nd['name'] for nd in j['nodes'] if nd.get('mesh')==j['meshes'].index(me)]
            if any(x in names[0] for x in ('Cap','Eye','Body','Hair')):
                print('  ',names[0],[(mats[pr['material']]['name'],sorted(pr['attributes']),j['accessors'][pr['indices']]['count']//3) for pr in me['primitives']])
