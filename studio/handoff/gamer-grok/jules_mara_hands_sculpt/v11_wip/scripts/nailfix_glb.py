# Set nail material baseColorFactor to the mean linear vertex colour, drop COLOR_0 from nail primitives.
import json, struct, sys
import numpy as np
src, dst = sys.argv[1], sys.argv[2]
d = open(src,'rb').read()
l = struct.unpack('<I', d[12:16])[0]
j = json.loads(d[20:20+l])
bin_start = 20 + l
blen = struct.unpack('<I', d[bin_start:bin_start+4])[0]
bindata = d[bin_start+8: bin_start+8+blen]
def acc(i):
    a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset',0) + a.get('byteOffset',0)
    comp = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dt = {5126:np.float32, 5123:np.uint16, 5121:np.uint8}[a['componentType']]
    arr = np.frombuffer(bindata, dtype=dt, count=a['count']*comp, offset=o).reshape(a['count'], comp).astype(float)
    if a.get('normalized'): arr /= np.iinfo(dt).max
    return arr
nail_mats = [i for i,m in enumerate(j['materials']) if 'nail' in m['name'].lower()]
cols = []
removed = 0
for m in j['meshes']:
    for p in m['primitives']:
        if p.get('material') in nail_mats and 'COLOR_0' in p['attributes']:
            cols.append(acc(p['attributes']['COLOR_0'])[:, :3])
            del p['attributes']['COLOR_0']
            removed += 1
cols = np.concatenate(cols)
mean = cols.mean(0)
for i in nail_mats:
    j['materials'][i].setdefault('pbrMetallicRoughness', {})['baseColorFactor'] = [float(mean[0]), float(mean[1]), float(mean[2]), 1.0]
js = json.dumps(j, separators=(',', ':')).encode()
js += b' ' * ((4 - len(js) % 4) % 4)
out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(bindata))
out += struct.pack('<II', len(js), 0x4E4F534A) + js
out += struct.pack('<II', len(bindata), 0x004E4942) + bindata
open(dst, 'wb').write(out)
print('nail mats', [j['materials'][i]['name'] for i in nail_mats], 'prims stripped', removed, 'mean linear colour', mean.round(4).tolist(), 'range', cols.min(0).round(3).tolist(), cols.max(0).round(3).tolist())
