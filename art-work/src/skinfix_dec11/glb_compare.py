"""glb_compare.py a.glb b.glb : checks that b keeps a's rig, bone names, mesh node names, morph target names,
animation names and materials (the 'nothing breaks' gate for the Dec 11 skin/mesh pass)."""
import json, struct, sys
def load(p):
    b = open(p, 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20+l])
A, B = load(sys.argv[1]), load(sys.argv[2])
def joints(j): return [j['nodes'][i]['name'] for s in j.get('skins', [])[:1] for i in s['joints']]
def meshnodes(j): return sorted(n['name'] for n in j['nodes'] if 'mesh' in n)
def morphs(j): return {m['name']: m.get('extras', {}).get('targetNames', []) for m in j['meshes']}
def anims(j): return sorted(a['name'] for a in j.get('animations', []))
def mats(j): return sorted(m['name'] for m in j.get('materials', []))
def imgs(j): return sorted(i.get('name', '') for i in j.get('images', []))
bad = 0
for nm, f in [('joints', joints), ('mesh nodes', meshnodes), ('animations', anims), ('materials', mats), ('images', imgs)]:
    a, b = f(A), f(B)
    if (sorted(a) if nm=='joints' else a) != (sorted(b) if nm=='joints' else b):
        missing = sorted(set(a) - set(b)); extra = sorted(set(b) - set(a))
        print('DIFF', nm, 'missing:', missing, 'extra:', extra); bad += bool(missing) or nm in ('joints',)
    else:
        print('SAME', nm, len(a))
ma, mb = morphs(A), morphs(B)
mk = [k for k in ma if ma[k] and ma[k] != mb.get(k)]
print('SAME morph names' if not mk else 'DIFF morphs %s' % mk); bad += bool(mk)
print('GLB_COMPARE', 'OK' if not bad else 'FAIL')
