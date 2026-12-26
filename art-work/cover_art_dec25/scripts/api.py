import bpy
print([n for n in dir(bpy.types) if 'Hair' in n or 'Curves' in n][:40])
print('hair_curves' , hasattr(bpy.data,'hair_curves'))
print([o for o in dir(bpy.ops.curves) if not o.startswith('_')])
import inspect
try:
    print(inspect.signature(bpy.types.Curves.add_curves))
except Exception as e: print(e)
print(bpy.app.version_string)
