
import bpy,sys,os,json,struct
R='/workspace/cover_quality_research_dec25/'
src='/workspace/college-hacker-game/art-work/cover_art_dec25/'
d=open(src+'models/jules_src_v11fix.glb','rb').read(); n=struct.unpack('<I',d[12:16])[0]; g=json.loads(d[20:20+n])
for m in g['materials']:
    e=m.get('extensions',{})
    if 'KHR_materials_sheen' in e: print('SHEEN',m['name'],e['KHR_materials_sheen'],m.get('pbrMetallicRoughness',{}).get('baseColorFactor'))
code=open(src+'scripts/baseline.py').read()
code=code.replace("sc.render.filepath=a[2]", "for m in bpy.data.materials:\n    if m.use_nodes:\n        for nd in m.node_tree.nodes:\n            if nd.type=='BSDF_PRINCIPLED':\n                for l in list(nd.inputs['Sheen Weight'].links): m.node_tree.links.remove(l)\n                nd.inputs['Sheen Weight'].default_value=0.0\nsc.render.filepath=a[2]")
sys.argv=['x','--',src+'models/jules_src_v11fix.glb','jules',R+'jules_face_nosheen.png']
exec(compile(code,'baseline_nosheen','exec'))
