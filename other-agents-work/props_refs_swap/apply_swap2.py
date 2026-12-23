import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
T = chr(9)

def ind(block, n):
    out = []
    for l in block.strip(chr(10)).split(chr(10)):
        out.append(T * n + l if l.strip() else l)
    return chr(10).join(out) + chr(10)

def between(s, start_marker, end_marker, new, include_start=False, include_end=False):
    a = s.index(start_marker)
    if not include_start:
        a += len(start_marker)
    b = s.index(end_marker, a)
    if include_end:
        b += len(end_marker)
    if s.count(start_marker) != 1:
        print("warn: start marker count", s.count(start_marker), start_marker)
    return s[:a] + new + s[b:]

def rep(s, old, new):
    assert s.count(old) == 1, (s.count(old), old)
    return s.replace(old, new)

s = rep(s, 'const PlayerScript := preload("res://scripts/player.gd")\n',
    'const PlayerScript := preload("res://scripts/player.gd")\nconst PR := preload("res://scripts/props_refs.gd")\n')
s = rep(s, 'const SEAT_TOP := 0.47\n',
    'const SEAT_TOP := 0.47\nconst COUCH_DROP := -0.015   # new couch seat cushion top is ~0.485; lowered so it matches SEAT_TOP 0.47\n')

# lamps
s = between(s, 'func _lamp(', 'func _shade_mat(',
    ind('''var metal := B.mat(Color(0.25, 0.2, 0.15), 0.4, 0.6)
# photo-referenced lamps (props_refs.gd)
if floor_lamp:
	PR.floor_lamp(self, pos, shade_color)
	B.omni(self, pos + Vector3(0, 1.5, 0), Color(1.0, 0.78, 0.5), energy, 6.5)
else:
	PR.table_lamp(self, pos, shade_color)
	B.omni(self, pos + Vector3(0, 0.42, 0), Color(1.0, 0.76, 0.48), energy, 5.0)
''', 1).join([chr(10), '']) )

# couch
anchor = 'B.mat(Color(0.3, 0.36, 0.32), 1.0), false)\n'
i = s.index('"BlanketHang"')
j = s.index(chr(10), i) + 1
s = s[:j] + ind('''# photo-referenced couch replaces the old block couch; old meshes hidden, their collision kept
for old_name in ["CouchBase", "CouchCushionL", "CouchCushionR", "CouchBack", "CouchArmL", "CouchArmR", "CouchFoot", "Pillow", "Blanket", "BlanketHang"]:
	for c in get_children():
		if String(c.name).begins_with(old_name) and c is MeshInstance3D:
			c.visible = false
PR.couch(self, Vector3(-0.9, COUCH_DROP, COUCH_Z))
''', 1) + s[j:]

# bookshelf: after the book while-loop, before framed pictures
k = s.index('# framed pictures on back wall')
k = s.rindex(chr(10), 0, k) + 1
s = s[:k] + ind('''# photo-referenced bookshelf replaces the old block shelf (old meshes hidden)
for c in get_children():
	if String(c.name) in ["Bookshelf", "ShelfBoard", "Book"] and c is MeshInstance3D:
		c.visible = false
var bs := PR.bookshelf(self, Vector3(-3.75, 0, -3.25))
bs.rotation_degrees.y = 0
''', 1) + s[k:]

# fridge body: from hollow body comment up to the StaticBody
s = between(s, '# hollow body: the old single solid box', 'var sb := StaticBody3D.new()',
    ind('''# photo-referenced hollow fridge (props_refs.gd) replaces the old block body, interior and door.
# Same local convention: front -Z, hinge on the left front edge, opens with positive rotation.y.
var new_fridge := PR.fridge(fridge, Vector3.ZERO, 0.0)
new_fridge.name = "FridgeModel"
fridge_pivot = new_fridge.get_node("FridgeDoorPivot")
fridge_beer = new_fridge.find_child("FridgeBeer", true, false)
''', 1), include_start=True)
# the comment line began after a tab; restore that tab
s = s.replace(chr(10) + '# photo-referenced hollow fridge', chr(10) + T + '# photo-referenced hollow fridge')

# cutting board and bread bag
a = s.index('B.box(self, "CuttingBoard"')
a = s.rindex(chr(10), 0, a) + 1
b = s.index('bag.rotation_degrees.y = 8')
b = s.index(chr(10), b) + 1
s = s[:a] + ind('''PR.cutting_board(self, BOARD_POS)
var loaf := PR.bread_loaf(self, Vector3(3.25, 0.93, 3.15))
loaf.rotation_degrees.y = 8
''', 1) + s[b:]

# kitchen run before kitchen table
k = s.index('# kitchen table with two chairs')
k = s.rindex(chr(10), 0, k) + 1
s = s[:k] + ind('''# photo-referenced cabinets, counter, backsplash, uppers and sink.
# Old counter top surface was 0.93; the new run's top is 0.905, so it is raised 0.025.
# Old meshes hidden; CounterFront keeps its collision.
for c in get_children():
	var cn := String(c.name)
	if cn in ["CounterFront", "CounterFrontTop", "CabDoor", "CabHandle", "Backsplash", "UpperCab", "UpperCab2", "Sink", "Faucet", "Spout"] and c is MeshInstance3D:
		c.visible = false
PR.kitchen_run(self, Vector3(3.75, 0.025, 3.18), 4.6, 0.64)
''', 1) + s[k:]

# beer bottle + bread slice
s = between(s, 'func _beer_bottle(parent: Node, pos: Vector3) -> Node3D:\n', 'func _bread_slice()',
    ind('''# photo-referenced bottle, centre origin like the old one (held offset and table placement unchanged)
return PR.beer_bottle(parent, pos, 0, true)
''', 1) + chr(10))
s = between(s, 'func _bread_slice() -> Node3D:\n', 'func _build_tv()',
    ind('''return PR.bread_slice()
''', 1) + chr(10))

# TV stand
a = s.index('B.box(self, "TVStand"')
a = s.rindex(chr(10), 0, a) + 1
b = s.index('B.box(self, "VHS"')
b = s.index(chr(10), b) + 1
s = s[:a] + ind('''var old_stand := B.box(self, "TVStand", Vector3(-0.9, 0.26, 3.15), Vector3(1.6, 0.52, 0.5), wood)
old_stand.visible = false   # keeps its collision
PR.tv_stand(self, Vector3(-0.9, 0, 3.15))
''', 1) + s[b:]
a = s.index('B.box(self, "TVBody"')
a = s.rindex(chr(10), 0, a) + 1
b = s.index('B.box(self, "TVFoot"')
b = s.index(chr(10), b) + 1
s = s[:a] + s[b:]
a = s.index('var screen := MeshInstance3D.new()')
a = s.rindex(chr(10), 0, a) + 1
b = s.index('tv_light = OmniLight3D.new()')
b = s.rindex(chr(10), 0, b) + 1
s = s[:a] + ind('''# photo-referenced CRT TV with the episode on its curved screen (screen mesh named TVScreen)
var tv := PR.crt_tv(self, Vector3(-0.9, 0.52, 3.12), tv_viewport.get_texture())
''', 1) + s[b:]

# table sandwich
s = between(s, 'func _make_sandwich_prop() -> Node3D:\n', 'func _place_food_on_table()',
    ind('''var sw := PR.sandwich(null, Vector3.ZERO, 4)   # origin at the bottom, same as before
sw.name = "TableSandwich"
return sw
''', 1) + chr(10))

# sandwich steps
a = s.index('var c := B.box(self, "CheeseSlice"')
a = s.rindex(chr(10), 0, a) + 1
b = s.index('board_items["cheese"] = c')
b = s.index(chr(10), b) + 1
s = s[:a] + ind('''# bread slice centre at +0.032, thickness 0.015 -> top at +0.0395
var c := PR.cheese_slice(self, BOARD_POS + Vector3(0, 0.0395, 0), 20)
board_items["cheese"] = c
''', 3) + s[b:]
a = s.index('var l := B.box(self, "LettuceLeaf"')
a = s.rindex(chr(10), 0, a) + 1
b = s.index('board_items["lettuce"] = l')
b = s.index(chr(10), b) + 1
s = s[:a] + ind('''var l := PR.lettuce_leaf(self, BOARD_POS + Vector3(0, 0.0435, 0), -12)
board_items["lettuce"] = l
''', 3) + s[b:]
s = rep(s, 's.position = BOARD_POS + Vector3(0, 0.07, 0)',
    '# lettuce top is about +0.0495; bread half thickness 0.0075 -> centre near +0.057' + chr(10) + T*3 + 's.position = BOARD_POS + Vector3(0, 0.0575, 0)')
a = s.index('var sw := Node3D.new()\n')
a = s.rindex(chr(10), 0, a) + 1
b = s.index('player.left_hand_attach.add_child(sw)')
b = s.rindex(chr(10), 0, b) + 1
s = s[:a] + ind('''var sw := PR.sandwich(null, Vector3.ZERO, 4)
sw.name = "HeldSandwich"
''', 3) + s[b:]

open(dst, 'w').write(s)
print("ok")
