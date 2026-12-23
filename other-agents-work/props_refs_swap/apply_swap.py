import sys
src = sys.argv[1]
dst = sys.argv[2]
s = open(src).read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit("pattern count %d != %d for:\n%s" % (n, count, old[:200]))
    s = s.replace(old, new)

rep('const PlayerScript := preload("res://scripts/player.gd")\n',
    'const PlayerScript := preload("res://scripts/player.gd")\nconst PR := preload("res://scripts/props_refs.gd")\n')

rep('''	if floor_lamp:
	B.cyl(self, "LampBase", pos + Vector3(0, 0.02, 0), 0.18, 0.2, 0.04, metal)
	B.cyl(self, "LampPole", pos + Vector3(0, 0.75, 0), 0.018, 0.018, 1.5, metal)
	var shade := B.cyl(self, "LampShade", pos + Vector3(0, 1.55, 0), 0.2, 0.28, 0.32, _shade_mat(shade_color), false)
	B.omni(self, pos + Vector3(0, 1.5, 0), Color(1.0, 0.78, 0.5), energy, 6.5)
else:
	B.cyl(self, "LampBase", pos + Vector3(0, 0.16, 0), 0.07, 0.1, 0.32, metal)
	B.cyl(self, "LampShade", pos + Vector3(0, 0.42, 0), 0.13, 0.19, 0.22, _shade_mat(shade_color), false)
	B.omni(self, pos + Vector3(0, 0.42, 0), Color(1.0, 0.76, 0.48), energy, 5.0)
''', '''	# photo-referenced lamps (props_refs.gd)
if floor_lamp:
	PR.floor_lamp(self, pos, shade_color)
	B.omni(self, pos + Vector3(0, 1.5, 0), Color(1.0, 0.78, 0.5), energy, 6.5)
else:
	PR.table_lamp(self, pos, shade_color)
	B.omni(self, pos + Vector3(0, 0.42, 0), Color(1.0, 0.76, 0.48), energy, 5.0)
''')

rep('''		B.box(self, "BlanketHang", Vector3(0.38, 0.32, COUCH_Z + 0.05), Vector3(0.04, 0.34, 0.8), B.mat(Color(0.3, 0.36, 0.32), 1.0), false)
''', '''		B.box(self, "BlanketHang", Vector3(0.38, 0.32, COUCH_Z + 0.05), Vector3(0.04, 0.34, 0.8), B.mat(Color(0.3, 0.36, 0.32), 1.0), false)
	# photo-referenced couch replaces the old block couch; old meshes hidden, their collision kept
	for old_name in ["CouchBase", "CouchCushionL", "CouchCushionR", "CouchBack", "CouchArmL", "CouchArmR", "CouchFoot", "Pillow", "Blanket", "BlanketHang"]:
		for c in get_children():
			if String(c.name) == old_name or String(c.name).begins_with(old_name):
				if c is MeshInstance3D:
					c.visible = false
	var new_couch := PR.couch(self, Vector3(-0.9, COUCH_DROP, COUCH_Z))
''')
rep('''const SEAT_TOP := 0.47
''', '''const SEAT_TOP := 0.47
const COUCH_DROP := -0.015   # new couch seat cushion top is ~0.485; lowered so it matches SEAT_TOP 0.47
''')

rep('''				x += w + 0.006
''', '''				x += w + 0.006
	# photo-referenced bookshelf replaces the old block shelf (old meshes hidden)
	for c in get_children():
		if String(c.name) in ["Bookshelf", "ShelfBoard", "Book"] and c is MeshInstance3D:
			c.visible = false
	var bs := PR.bookshelf(self, Vector3(-3.75, 0, -3.25))
	bs.rotation_degrees.y = 0
''')

start = s.index('\t# hollow body: the old single solid box')
end = s.index('\tvar sb := StaticBody3D.new()\n\tvar cs := CollisionShape3D.new()\n\tvar bs := BoxShape3D.new()\n\tbs.size = Vector3(0.85, 1.9, 0.85)')
s = s[:start] + '''\t# photo-referenced hollow fridge (props_refs.gd) replaces the old block body, interior and door.
\t# Same local convention: front -Z, hinge on the left front edge, opens with positive rotation.y.
\tvar new_fridge := PR.fridge(fridge, Vector3.ZERO, 0.0)
\tnew_fridge.name = "FridgeModel"
\tfridge_pivot = new_fridge.get_node("FridgeDoorPivot")
\tfridge_beer = new_fridge.find_child("FridgeBeer", true, false)
''' + s[end:]

rep('''		B.box(self, "CuttingBoard", BOARD_POS + Vector3(0, 0.012, 0), Vector3(0.5, 0.024, 0.34), B.mat(Color(0.62, 0.45, 0.28), 0.7), false)
	var bread := B.mat(Color(0.85, 0.68, 0.42), 0.9)
	var bag := B.box(self, "BreadBag", Vector3(3.25, 0.99, 3.15), Vector3(0.34, 0.12, 0.2), B.mat(Color(0.8, 0.75, 0.6), 0.5), false)
	bag.rotation_degrees.y = 8
''', '''		PR.cutting_board(self, BOARD_POS)
	var loaf := PR.bread_loaf(self, Vector3(3.25, 0.93, 3.15))
	loaf.rotation_degrees.y = 8
''')

rep('''		# kitchen table with two chairs
''', '''		# photo-referenced cabinets, counter, backsplash, uppers and sink.
	# Old counter top surface was 0.93; the new run's top is 0.905, so it is raised 0.025.
	# Old meshes hidden; CounterFront keeps its collision.
	for c in get_children():
		var cn := String(c.name)
		if cn in ["CounterFront", "CounterFrontTop", "CabDoor", "CabHandle", "Backsplash", "UpperCab", "UpperCab2", "Sink", "Faucet", "Spout"] and c is MeshInstance3D:
			c.visible = false
	PR.kitchen_run(self, Vector3(3.75, 0.025, 3.18), 4.6, 0.64)
	# kitchen table with two chairs
''')

rep('''	func _beer_bottle(parent: Node, pos: Vector3) -> Node3D:
	var n := Node3D.new()
	n.name = "BeerBottle"
	parent.add_child(n)
	n.position = pos
	var glass := B.mat(Color(0.35, 0.18, 0.05), 0.15, 0.1)
	B.cyl(n, "Body", Vector3(0, 0.0, 0), 0.032, 0.032, 0.17, glass)
	B.cyl(n, "Neck", Vector3(0, 0.115, 0), 0.013, 0.03, 0.07, glass)
	B.cyl(n, "Cap", Vector3(0, 0.155, 0), 0.014, 0.014, 0.012, B.mat(Color(0.75, 0.6, 0.2), 0.3, 0.8))
	B.cyl(n, "Label", Vector3(0, -0.01, 0), 0.033, 0.033, 0.08, B.mat(Color(0.85, 0.78, 0.55), 0.6))
	return n
''', '''	func _beer_bottle(parent: Node, pos: Vector3) -> Node3D:
	# photo-referenced bottle, centre origin like the old one (held offset and table placement unchanged)
	return PR.beer_bottle(parent, pos, 0, true)
''')

rep('''	func _bread_slice() -> Node3D:
	var n := Node3D.new()
	B.box(n, "Crust", Vector3(0, 0, 0), Vector3(0.13, 0.016, 0.13), B.mat(Color(0.62, 0.4, 0.2), 0.9), false)
	B.box(n, "Crumb", Vector3(0, 0.002, 0), Vector3(0.112, 0.017, 0.112), B.mat(Color(0.92, 0.84, 0.66), 0.95), false)
	return n
''', '''	func _bread_slice() -> Node3D:
	return PR.bread_slice()
''')

rep('''		B.box(self, "TVStand", Vector3(-0.9, 0.26, 3.15), Vector3(1.6, 0.52, 0.5), wood)
	B.box(self, "VHS", Vector3(-1.35, 0.3, 2.88), Vector3(0.2, 0.04, 0.12), B.mat(Color(0.08, 0.08, 0.08)), false)
''', '''		var old_stand := B.box(self, "TVStand", Vector3(-0.9, 0.26, 3.15), Vector3(1.6, 0.52, 0.5), wood)
	old_stand.visible = false   # keeps its collision
	PR.tv_stand(self, Vector3(-0.9, 0, 3.15))
''')
rep('''		B.box(self, "TVBody", Vector3(-0.9, 0.88, 3.12), Vector3(1.05, 0.72, 0.5), plastic)
	B.box(self, "TVFoot", Vector3(-0.9, 0.53, 3.12), Vector3(0.5, 0.03, 0.3), plastic, false)
''', '')
a = s.index('\tvar screen := MeshInstance3D.new()\n\tscreen.name = "TVScreen"')
b = s.index('\ttv_light = OmniLight3D.new()')
s = s[:a] + '''\t# photo-referenced CRT TV with the episode on its curved screen (screen mesh named TVScreen)
\tvar tv := PR.crt_tv(self, Vector3(-0.9, 0.52, 3.12), tv_viewport.get_texture())
''' + s[b:]

rep('''	func _make_sandwich_prop() -> Node3D:
	var sw := Node3D.new()
	sw.name = "TableSandwich"
	# bottom bread with crust, cheese, lettuce sticking out, top bread, toothpick
	var b1 := _bread_slice()
	sw.add_child(b1)
	b1.position = Vector3(0, 0.008, 0)
	B.box(sw, "Cheese", Vector3(0, 0.02, 0), Vector3(0.14, 0.008, 0.14), B.mat(Color(0.98, 0.78, 0.22), 0.4), false).rotation_degrees.y = 25
	B.box(sw, "Lettuce", Vector3(0, 0.028, 0), Vector3(0.16, 0.007, 0.15), B.mat(Color(0.4, 0.66, 0.26), 0.8), false).rotation_degrees.y = -15
	var b2 := _bread_slice()
	sw.add_child(b2)
	b2.position = Vector3(0, 0.04, 0)
	return sw
''', '''	func _make_sandwich_prop() -> Node3D:
	var sw := PR.sandwich(null, Vector3.ZERO, 4)   # origin at the bottom, same as before
	sw.name = "TableSandwich"
	return sw
''')

rep('''			2:
			var c := B.box(self, "CheeseSlice", BOARD_POS + Vector3(0, 0.048, 0), Vector3(0.12, 0.008, 0.12), B.mat(Color(0.98, 0.78, 0.22), 0.4), false)
			c.rotation_degrees.y = 20
			board_items["cheese"] = c
''', '''			2:
			# bread slice centre at +0.032, thickness 0.015 -> top at +0.0395
			var c := PR.cheese_slice(self, BOARD_POS + Vector3(0, 0.0395, 0), 20)
			board_items["cheese"] = c
''')
rep('''			3:
			var l := B.box(self, "LettuceLeaf", BOARD_POS + Vector3(0, 0.058, 0), Vector3(0.15, 0.008, 0.14), B.mat(Color(0.4, 0.66, 0.26), 0.8), false)
			l.rotation_degrees.y = -12
			board_items["lettuce"] = l
''', '''			3:
			var l := PR.lettuce_leaf(self, BOARD_POS + Vector3(0, 0.0435, 0), -12)
			board_items["lettuce"] = l
''')
rep('''				s.position = BOARD_POS + Vector3(0, 0.07, 0)
			board_items["top"] = s
''', '''				# lettuce top is about +0.0495; bread half thickness 0.0075 -> centre at +0.057
			s.position = BOARD_POS + Vector3(0, 0.0575, 0)
			board_items["top"] = s
''')
rep('''			var sw := Node3D.new()
		sw.name = "HeldSandwich"
		var y := 0.0
		for part in [["b", 0.016, Color(0.9, 0.8, 0.62)], ["c", 0.008, Color(0.98, 0.78, 0.22)], ["l", 0.008, Color(0.4, 0.66, 0.26)], ["t", 0.016, Color(0.9, 0.8, 0.62)]]:
			B.box(sw, "L", Vector3(0, y + part[1] * 0.5, 0), Vector3(0.12, part[1], 0.12), B.mat(part[2], 0.9), false)
			y += part[1]
''', '''			var sw := PR.sandwich(null, Vector3.ZERO, 4)
		sw.name = "HeldSandwich"
''')

open(dst, 'w').write(s)
print("ok")
