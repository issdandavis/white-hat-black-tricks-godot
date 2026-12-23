s=open('build_vehicles.py').read()
a=s.index('    # rotate everything so +Z')
b=s.index('    return body, wheels, P, dict(length=L + 0.12')
new = '''    # rotate meshes so the bus faces +X (placeholder bus node faces +X). Game (x,y,z) -> (z, y, -x)
    # == Blender rotation of -90 deg about Z. Wheel origins stay at the wheel centres so they can spin.
    Rb = Matrix.Rotation(math.radians(-90), 4, "Z")
    for ob in [body] + wheels:
        ob.data.transform(Rb)
        ob.location = Rb @ ob.location
    bpy.context.view_layer.update()
'''
s=s[:a]+new+s[b:]
open('build_vehicles.py','w').write(s)
