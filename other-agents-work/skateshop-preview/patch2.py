
p='/workspace/skateshop-preview/preview.gd'; s=open(p).read()
def rep(a,b):
    global s
    assert a in s, a[:60]
    s=s.replace(a,b)
rep('fill.position = Vector3(0, 3.2, 0.5); fill.light_energy = 0.9','fill.position = Vector3(-0.3, 2.6, 2.6); fill.light_energy = 2.2')
rep('cam.position = Vector3(-1.3, 1.85, 6.3); cam.look_at(Vector3(-1.9, 1.8, -3.5)); cam.fov = 55','cam.position = Vector3(-1.0, 1.8, 6.0); cam.look_at(Vector3(-2.3, 1.75, -3.6)); cam.fov = 50')
rep('cam.position = Vector3(2.4, 1.8, 3.3); cam.look_at(Vector3(-3.4, 1.2, -1.6)); cam.fov = 70','cam.position = Vector3(3.3, 1.75, 2.9); cam.look_at(Vector3(-3.2, 1.25, -2.2)); cam.fov = 75')
rep('cam.position = Vector3(3.9, 1.9, 3.7); cam.look_at(Vector3(2.9, 1.2, 1.6)); cam.fov = 55','cam.position = Vector3(2.2, 1.85, -0.4); cam.look_at(Vector3(3.0, 1.05, 1.6)); cam.fov = 55')
# interior lights grouping: NightLights holds all shop lights
rep('''	var nl := Node3D.new(); nl.name = "NightLights"; root.add_child(nl)
	for c in [lights, porch]:
		for l in c.get_children(): l.reparent(nl) if false else null
	return root''','''	var nl := Node3D.new(); nl.name = "NightLights"; root.add_child(nl)
	lights.reparent(nl); porch.reparent(nl)
	st.reparent(nl)
	nl.visible = night
	return root''')
open(p,'w').write(s)
print('ok')
