"""Copy selected bone channels of selected clips from a baked GLB into the original GLB (append accessors)."""
import json, struct, sys, numpy as np
ORIG, BAKED, OUT, SPEC = sys.argv[1:5]
spec = json.load(open(SPEC))
def load(p):
    b = open(p,'rb').read()
    l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+l])
    bl = struct.unpack('<I', b[20+l:24+l])[0]; buf = bytearray(b[28+l:28+l+bl])
    return j, buf
jo, bo = load(ORIG); jn, bn = load(BAKED)
def read(j, buf, i):
    a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]
    n = {'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
    off = bv.get('byteOffset',0) + a.get('byteOffset',0)
    return np.frombuffer(bytes(buf), dtype=np.float32, count=a['count']*n, offset=off).reshape(a['count'], n).copy()
def append(arr, typ):
    while len(bo) % 4: bo.append(0)
    off = len(bo); raw = arr.astype(np.float32).tobytes(); bo.extend(raw)
    jo['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(raw)})
    acc = {'bufferView':len(jo['bufferViews'])-1,'componentType':5126,'count':int(arr.shape[0]),'type':typ}
    if typ == 'SCALAR':
        acc['min'] = [float(arr.min())]; acc['max'] = [float(arr.max())]
    jo['accessors'].append(acc)
    return len(jo['accessors']) - 1
log = []
for clip, bones in spec['clips'].items():
    ao = [x for x in jo['animations'] if x['name']==clip][0]
    an = [x for x in jn['animations'] if x['name']==clip][0]
    for ch in ao['channels']:
        nm = jo['nodes'][ch['target']['node']]['name']; path = ch['target']['path']
        if nm not in bones or path not in ('rotation','translation'): continue
        chn = [x for x in an['channels'] if jn['nodes'][x['target']['node']]['name']==nm and x['target']['path']==path][0]
        so = ao['samplers'][ch['sampler']]; sn = an['samplers'][chn['sampler']]
        tin = read(jn, bn, sn['input']); tout = read(jn, bn, sn['output'])
        typ = 'VEC4' if path=='rotation' else 'VEC3'
        new_in = append(tin.reshape(-1,1), 'SCALAR'); new_out = append(tout, typ)
        ao['samplers'].append({'input':new_in,'output':new_out,'interpolation':sn.get('interpolation','LINEAR')})
        ch['sampler'] = len(ao['samplers']) - 1
        log.append((clip, nm, path, len(tin)))
jo['buffers'][0]['byteLength'] = len(bo)
js = json.dumps(jo, separators=(',',':')).encode()
while len(js) % 4: js += b' '
while len(bo) % 4: bo.append(0)
out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(bo))
out += struct.pack('<II', len(js), 0x4E4F534A) + js
out += struct.pack('<II', len(bo), 0x004E4942) + bytes(bo)
open(OUT,'wb').write(out)
print('PATCHED', len(log), sorted(set((c,n) for c,n,_,_ in log)))
