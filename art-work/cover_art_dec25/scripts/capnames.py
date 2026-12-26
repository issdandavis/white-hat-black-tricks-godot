import json,struct,sys,glob,os
files=sys.argv[1:]
for p in files:
    b=open(p,'rb').read()
    if b[:4]!=b'glTF':
        print('not glb', p); continue
    ln=struct.unpack('<I',b[12:16])[0]
    j=json.loads(b[20:20+ln])
    names=[n.get('name','') for n in j.get('nodes',[])]
    print('==', p, len(names))
    print('  ', [n for n in names if any(k in n.lower() for k in ('cap','hat','brim','helm','hair','hood','jacket','denim'))])
