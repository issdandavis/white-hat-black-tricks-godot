"""Post-process baked GLB: move wrinkle colour (COLOR_1 = ownership, half-length) into COLOR_0 so engines that
expose only the first colour set (Godot COLOR) can read it; body skin had no authored vertex colours."""
import sys, json, struct
sys.path.insert(0, '/workspace/gra50_bend_wrinkles_growth')
from glb import load
inp, outp = sys.argv[1:3]
j, b = load(inp)
n = 0
for node in j['nodes']:
    if 'mesh' in node and node.get('name', '').endswith('_Body'):
        for p in j['meshes'][node['mesh']]['primitives']:
            at = p['attributes']
            if 'COLOR_1' in at:
                at['COLOR_0'] = at.pop('COLOR_1'); n += 1
js = json.dumps(j, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
bb = bytes(b)
while len(bb) % 4: bb += b'\0'
total = 12 + 8 + len(js) + 8 + len(bb)
with open(outp, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, total))
    f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
    f.write(struct.pack('<II', len(bb), 0x004E4942)); f.write(bb)
print('moved', n)
