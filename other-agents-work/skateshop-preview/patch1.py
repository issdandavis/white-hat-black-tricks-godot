
p='/workspace/skateshop-preview/preview.gd'; s=open(p).read()
def rep(a,b):
    global s
    assert a in s, a[:60]
    s=s.replace(a,b)
rep('wb.rotation.y = -PI / 2','wb.rotation.y = PI / 2')
rep('wb.position = Vector3(-3.45, 0.16, 0.6)','wb.position = Vector3(-4.42, 0.16, -0.4)')
rep('sd.position = Vector3(4.2, 0.16, 2.9)','sd.position = Vector3(-4.55, 0.16, 2.3)')
rep('sd.rotation.y = 0.3','sd.rotation.y = PI / 2')
rep('''	var root := build_shop()''','''	var root := build_shop()
	_ground()''')
rep('''func inst(name''','''func _ground() -> void:
	if get_root().get_node_or_null("PreviewGround"): return
	var g := MeshInstance3D.new(); g.name = "PreviewGround"
	var pm := PlaneMesh.new(); pm.size = Vector2(160, 160); g.mesh = pm
	var m := StandardMaterial3D.new(); m.albedo_color = Color("#6E7560"); m.roughness = 0.95; g.material_override = m
	g.position = Vector3(0, -0.26, 0); get_root().add_child(g)

func inst(name''')
rep('''		l.name = "Pendant_%d" % lights.get_child_count(); lights.add_child(l)''','''		l.name = "Pendant_%d" % lights.get_child_count(); lights.add_child(l)
		var sh := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = 0.05; cm.bottom_radius = 0.24; cm.height = 0.18
		var smat := StandardMaterial3D.new(); smat.albedo_color = Color("#14585A"); smat.roughness = 0.5; cm.material = smat; sh.mesh = cm
		sh.position = p + Vector3(0, 0.12, 0); sh.name = l.name + "_Shade"; lights.add_child(sh)
		var cord := MeshInstance3D.new(); var cc := CylinderMesh.new(); cc.top_radius = 0.008; cc.bottom_radius = 0.008; cc.height = 4.3 - (p.y + 0.21)
		var cmat := StandardMaterial3D.new(); cmat.albedo_color = Color("#1E2022"); cc.material = cmat; cord.mesh = cc
		cord.position = Vector3(p.x, (4.3 + p.y + 0.21) / 2, p.z); cord.name = l.name + "_Cord"; lights.add_child(cord)
		var bulb := MeshInstance3D.new(); var bs := SphereMesh.new(); bs.radius = 0.06; bs.height = 0.12
		var bm := StandardMaterial3D.new(); bm.albedo_color = Color("#FFE2B8"); bm.emission_enabled = true; bm.emission = Color("#FFC48A"); bm.emission_energy_multiplier = 3.0
		bs.material = bm; bulb.mesh = bs; bulb.position = p + Vector3(0, 0.02, 0); bulb.name = l.name + "_Bulb"; lights.add_child(bulb)''')
rep('''		"interior":
			cam.position = Vector3(1.6, 1.75, 3.4); cam.look_at(Vector3(-2.6, 1.5, -3.0)); cam.fov = 68''','''		"interior":
			cam.position = Vector3(2.4, 1.8, 3.3); cam.look_at(Vector3(-3.4, 1.2, -1.6)); cam.fov = 70''')
rep('''		"props":
			cam.position = Vector3(3.6, 1.9, 3.6); cam.look_at(Vector3(-1.0, 1.0, -1.5)); cam.fov = 70''','''		"props":
			cam.position = Vector3(3.9, 1.9, 3.7); cam.look_at(Vector3(2.9, 1.2, 1.6)); cam.fov = 55
		"bench":
			cam.position = Vector3(-2.6, 1.8, 1.6); cam.look_at(Vector3(-4.4, 1.0, -0.4)); cam.fov = 55
		"door":
			cam.position = Vector3(2.9, 1.8, 7.2); cam.look_at(Vector3(2.9, 1.5, 4.0)); cam.fov = 50''')
open(p,'w').write(s)
print("patched")
