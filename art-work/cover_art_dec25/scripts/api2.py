import bpy
h=bpy.data.hair_curves.new('h')
print([a for a in dir(h) if not a.startswith('_')])
try:
    h.add_curves([4,5]); print('added', len(h.curves), len(h.points))
    print([a for a in dir(h.curves[0]) if not a.startswith('_')])
except Exception as e: print('err',e)
print([a for a in dir(h.attributes) ])
