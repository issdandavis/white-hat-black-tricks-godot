"""Pack wrinkle attributes for Godot's Compatibility renderer, which has no UV3 in shaders.
Input: GLB from fix_glb_attrs.py (TEXCOORD_1 = (t, 1-depth), TEXCOORD_2 = (palm, slotcode), COLOR_0 = (own, half, slotcode, 0)).
Output: COLOR_0 = (ownership, half-length, slot code, palm factor); TEXCOORD_2 dropped."""
import sys, json, struct
import numpy as np
sys.path.insert(0, '/workspace/gra50_bend_wrinkles_growth')
from glb import load, acc
inp, outp = sys.argv[1:3]
j, b = load(inp)
b = bytearray(b)
def add_view_acc(arr, ctype, typ, normalized):
    while len(b) % 4: b.append(0)
    off = len(b); raw = arr.tobytes(); b.extend(raw)
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
    a = {'bufferView': len(j['bufferViews']) - 1, 'componentType': ctype, 'count': int(arr.shape[0]), 'type': typ}
    if normalized: a['normalized'] = True
    j['accessors'].append(a)
    return len(j['accessors']) - 1
for node in j['nodes']:
    if 'mesh' in node and node.get('name', '').endswith('_Body'):
        for p in j['meshes'][node['mesh']]['primitives']:
            at = p['attributes']
            col = acc(j, b, at['COLOR_0']).astype(float)
            ct = j['accessors'][at['COLOR_0']]['componentType']
            col /= {5121: 255, 5123: 65535, 5126: 1}[ct]
            uv3 = acc(j, b, at['TEXCOORD_2']).astype(float)
            out = np.zeros((col.shape[0], 4), np.uint16)
            out[:, 0] = np.round(np.clip(col[:, 0], 0, 1) * 65535)
            out[:, 1] = np.round(np.clip(col[:, 1], 0, 1) * 65535)
            out[:, 2] = np.round(np.clip(uv3[:, 1], 0, 1) * 65535)
            out[:, 3] = np.round(np.clip(uv3[:, 0], 0, 1) * 65535)
            at['COLOR_0'] = add_view_acc(out, 5123, 'VEC4', True)
            at.pop('TEXCOORD_2', None)
            print('packed', node['name'], out.shape)
j['buffers'][0]['byteLength'] = len(b)
js = json.dumps(j, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
while len(b) % 4: b.append(0)
j['buffers'][0]['byteLength'] = len(b)
js = json.dumps(j, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
with open(outp, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(b)))
    f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
    f.write(struct.pack('<II', len(b), 0x004E4942)); f.write(bytes(b))
