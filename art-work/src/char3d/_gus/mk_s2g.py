"""Generate s2g_build_gus.py from s2t_build_theo.py + _gus/clothes_block.py + _gus/covered_block.py. usage: python3 _gus/mk_s2g.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
s=open('s2t_build_theo.py').read(); L=s.split('\n')
def idx(prefix, start=0):
    for i in range(start,len(L)):
        if L[i].startswith(prefix): return i
    raise SystemExit('nf '+prefix)
a=idx('ax = np.abs(mesh_co[:, 0])'); b=idx('for o in cords: bpy.ops')
L[a:b+1]=open('_gus/clothes_block.py').read().rstrip('\n').split('\n')
a=idx('def covered(p):'); L[a:a+6]=open('_gus/covered_block.py').read().rstrip('\n').split('\n')
a=idx('for o in (mouth, lashes, top, pants, shoes, hair):'); L[a]='for o in (mouth, lashes, top, vest, pants, shoes, hair, cap):'
a=idx('brow_objs = [brow_card('); L.insert(a+1,'brow_objs = brow_objs + [mustache]   # the mustache follows the face shape keys the same way')
a=idx('for o in cords:'); L[a+1]='    bind(o, "lowerarm_l")'
L.insert(a+2,'for o in (visor, braid, pin):\n    bind(o, "head")')
a=idx('# ---------------------------------------------------------------- 10. materials'); b=idx('for o in bpy.data.objects:', a)
L[a+1:b]=open('_gus/materials_block.py').read().rstrip('\n').split('\n')
a=idx('for m in arm_mods: m.show_viewport = True'); L.insert(a,'for o in brow_objs:\n    for kk in o.data.shape_keys.key_blocks: kk.value = 0.0   # new keys come in at 1.0 here; the face rests at 0')
s='\n'.join(L)
s=s.replace('Theo_','Gus_').replace('theo_','gus_')
s=s.replace(s[:s.index('import bpy')], open('_gus/header.txt').read())
old_macro=s[s.index('macro.update('):s.index('TargetService.bake_targets(h)')]
s=s.replace(old_macro,open('_gus/macro_block.py').read())
s=s.replace('# ---------------------------------------------------------------- 3. real-world height 1.84 m (tall, lanky)','# ---------------------------------------------------------------- 3. real-world height 1.76 m (stocky, a driver\'s belly)')
assert 's = 1.84 / top' in s
s=s.replace('s = 1.84 / top','s = 1.76 / top')
bad=[l for l in s.split('\n') if 'Theo' in l and 's2t_build_theo' not in l]
assert not bad, bad
open('s2g_build_gus.py','w').write(s); print("WROTE s2g_build_gus.py", len(s.split('\n')), "lines")
