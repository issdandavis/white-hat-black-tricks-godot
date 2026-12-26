import bpy
p=bpy.context.preferences.addons.get('cycles')
if p:
    cp=p.preferences
    for t in ('OPTIX','CUDA','HIP','ONEAPI'):
        try:
            cp.compute_device_type=t
            cp.get_devices()
            print(t, [(d.name,d.type) for d in cp.devices])
        except Exception as e: print(t,'err',e)
print('looks', [i.identifier for i in bpy.context.scene.view_settings.bl_rna.properties['look'].enum_items][:20])
