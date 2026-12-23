class_name AcademyRooms
extends RefCounted
## v8: the inside of Harbor State's school buildings. Each room is a small walkable set built far
## from town (like the hearing stage) and shown only while Jules is in it, so the town pays nothing
## for it. Doors on the campus buildings take him in and out (academy.gd).
## Room-local space: floor at y = 0, the exit door on the +Z wall, the room's "front" at -Z.

const GOLD := Color(1.0, 0.8, 0.25)
const CYAN := Color(0.2, 0.95, 1.0)
const PINK := Color(1.0, 0.3, 0.75)
const BRICK := Color(0.72, 0.42, 0.34)
const PLASTER := Color(0.93, 0.9, 0.84)
const WOOD := Color(0.55, 0.38, 0.25)
const WOOD_DK := Color(0.36, 0.24, 0.16)

## Common shell: floor, four walls, a ceiling you can see from inside only, warm lights,
## the exit door + sign. Returns the room node (hidden until entered).
static func shell(w: WorldBuilder, parent: Node3D, origin: Vector3, size: Vector3, wall: Color, floor_c: Color, title: String) -> Node3D:
	var r := Node3D.new()
	r.name = "Room_" + title.replace(" ", "_")
	r.position = origin
	r.visible = false
	parent.add_child(r)
	var W := size.x
	var H := size.y
	var D := size.z
	w.box(r, Vector3(W + 0.4, 0.3, D + 0.4), Vector3(0, -0.15, 0), floor_c)
	var fh := w.box(r, Vector3(W, 0.02, D), Vector3(0, 0.011, 0), floor_c.lightened(0.08), false)
	var whs: Array = []
	whs.append(w.box(r, Vector3(W + 0.4, H, 0.2), Vector3(0, H / 2, -D / 2 - 0.1), wall))
	whs.append(w.box(r, Vector3(0.2, H, D), Vector3(-W / 2 - 0.1, H / 2, 0), wall))
	whs.append(w.box(r, Vector3(0.2, H, D), Vector3(W / 2 + 0.1, H / 2, 0), wall))
	# front (+Z) wall with the exit door gap in the middle
	var side := (W - 1.6) / 2.0
	whs.append(w.box(r, Vector3(side, H, 0.2), Vector3(-W / 2 + side / 2, H / 2, D / 2 + 0.1), wall))
	whs.append(w.box(r, Vector3(side, H, 0.2), Vector3(W / 2 - side / 2, H / 2, D / 2 + 0.1), wall))
	whs.append(w.box(r, Vector3(1.6, H - 2.4, 0.2), Vector3(0, 2.4 + (H - 2.4) / 2, D / 2 + 0.1), wall))
	InteriorDress.room(w, r, size, title, fh, whs)     # looks pass §4: real surfaces, chair rail, ceiling collider
	w.box(r, Vector3(1.4, 2.3, 0.06), Vector3(0, 1.15, D / 2 + 0.2), Color(0.95, 0.85, 0.55), false, 0.6)
	w.make_sign(r, "EXIT → campus  [E]", Vector3(0, 2.65, D / 2 - 0.02), GOLD, 26, 180.0)
	# skirting + a trim band so the walls read as built, not boxes
	for z in [-D / 2 + 0.02, D / 2 - 0.02]:
		w.box(r, Vector3(W, 0.16, 0.04), Vector3(0, 0.08, z), WOOD_DK, false)
		w.box(r, Vector3(W, 0.1, 0.04), Vector3(0, H - 0.4, z), GOLD.darkened(0.25), false)
	for x in [-W / 2 + 0.02, W / 2 - 0.02]:
		w.box(r, Vector3(0.04, 0.16, D), Vector3(x, 0.08, 0), WOOD_DK, false)
		w.box(r, Vector3(0.04, 0.1, D), Vector3(x, H - 0.4, 0), GOLD.darkened(0.25), false)
	# ceiling: a downward-facing quad (no collision, invisible from above for the camera)
	var ceil := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(W, D)
	ceil.mesh = q
	ceil.rotation_degrees.x = 90.0
	ceil.position = Vector3(0, H, 0)
	var cm := StandardMaterial3D.new()
	cm.albedo_color = Color(0.96, 0.95, 0.92)
	cm.cull_mode = BaseMaterial3D.CULL_BACK
	ceil.material_override = cm
	ceil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	r.add_child(ceil)
	# ceiling lights: emissive panels + a few omni lights (no shadows: cheap)
	var nx := maxi(1, int(W / 6.0))
	var nz := maxi(1, int(D / 6.0))
	for ix in nx:
		for iz in nz:
			var p := Vector3(-W / 2 + (ix + 0.5) * W / nx, H - 0.05, -D / 2 + (iz + 0.5) * D / nz)
			w.box(r, Vector3(1.2, 0.06, 0.6), p, Color(1, 0.97, 0.88), false, 1.2)
			var l := OmniLight3D.new()
			l.light_color = Color(1.0, 0.93, 0.82)
			l.light_energy = 1.1
			l.omni_range = maxf(W, D) * 0.7
			l.position = p - Vector3(0, 0.4, 0)
			l.shadow_enabled = false
			r.add_child(l)
	return r

static func column(w: WorldBuilder, r: Node3D, p: Vector3, h: float) -> void:
	w.cyl(r, 0.32, h - 0.5, p + Vector3(0, 0.25 + (h - 0.5) / 2, 0), PLASTER, true)
	w.box(r, Vector3(0.85, 0.25, 0.85), p + Vector3(0, 0.125, 0), PLASTER.darkened(0.08), false)
	w.box(r, Vector3(0.95, 0.25, 0.95), p + Vector3(0, h - 0.125, 0), PLASTER.darkened(0.08), false)

static func desk(w: WorldBuilder, r: Node3D, p: Vector3, rot := 0.0, screen := false, tint := 1.0) -> Node3D:
	var d := Node3D.new()
	d.position = p
	d.rotation.y = rot
	r.add_child(d)
	var wood := Color(WOOD.r * tint, WOOD.g * tint, WOOD.b * tint)
	w.box(d, Vector3(1.2, 0.06, 0.6), Vector3(0, 0.74, 0), wood, false)
	for sx in [-0.55, 0.55]:
		w.box(d, Vector3(0.05, 0.72, 0.55), Vector3(sx, 0.36, 0), WOOD_DK, false)
	w.box(d, Vector3(1.2, 0.74, 0.04), Vector3(0, 0.37, -0.28), WOOD_DK, true)
	w.box(d, Vector3(0.46, 0.06, 0.46), Vector3(0, 0.46, 0.55), Color(0.2, 0.22, 0.35), false)   # chair
	w.box(d, Vector3(0.46, 0.5, 0.06), Vector3(0, 0.72, 0.78), Color(0.2, 0.22, 0.35), false)
	if screen:
		w.box(d, Vector3(0.62, 0.4, 0.04), Vector3(0, 1.0, -0.18), Color(0.08, 0.08, 0.12), false)
		w.box(d, Vector3(0.56, 0.34, 0.02), Vector3(0, 1.0, -0.155), CYAN, false, 1.2)
		w.box(d, Vector3(0.45, 0.02, 0.15), Vector3(0, 0.78, 0.05), Color(0.15, 0.15, 0.2), false)
	return d

static func shelf(w: WorldBuilder, r: Node3D, p: Vector3, length: float, rot := 0.0, rng_seed := 1) -> void:
	var s := Node3D.new()
	s.position = p
	s.rotation.y = rot
	r.add_child(s)
	w.box(s, Vector3(length, 2.4, 0.4), Vector3(0, 1.2, -0.05), WOOD_DK)
	var rng := RandomNumberGenerator.new()
	rng.seed = rng_seed
	var cols := [Color(0.75, 0.2, 0.2), Color(0.2, 0.45, 0.8), Color(0.9, 0.75, 0.3), Color(0.3, 0.6, 0.35), Color(0.55, 0.3, 0.6), Color(0.9, 0.9, 0.85)]
	for row in 4:
		var y := 0.15 + row * 0.58
		w.box(s, Vector3(length, 0.04, 0.38), Vector3(0, y, 0.16), WOOD, false)
		var x := -length / 2 + 0.05
		while x < length / 2 - 0.12:
			var bw := rng.randf_range(0.05, 0.11)
			var bh := rng.randf_range(0.3, 0.46)
			w.box(s, Vector3(bw, bh, 0.26), Vector3(x + bw / 2, y + 0.02 + bh / 2, 0.18), cols[rng.randi() % cols.size()], false)
			x += bw + 0.008

static func pennant(w: WorldBuilder, r: Node3D, p: Vector3, c: Color, text: String, rot := 0.0) -> void:
	var b := w.box(r, Vector3(1.1, 1.6, 0.04), p, c, false)
	b.rotation.y = rot
	var l := w.make_sign(b, text, Vector3(0, 0.1, 0.03), Color(1, 1, 1), 20, 0.0)
	l.outline_size = 6

# ------------------------------------------------------------------ the rooms
## Lecture hall (Learning Commons 101): rows of desks facing a big board, Greek columns.
static func lecture(w: WorldBuilder, parent: Node3D, origin: Vector3) -> Dictionary:
	var r := shell(w, parent, origin, Vector3(18, 5.0, 16), PLASTER, Color(0.45, 0.3, 0.32), "Lecture Hall")
	var info := {"node": r, "seats": [], "prof": Vector3(0, 0, -5.6), "spawn": Vector3(0, 0.1, 6.6), "exit": Vector3(0, 0, 7.6)}
	# stage + board
	w.box(r, Vector3(10, 0.3, 3.0), Vector3(0, 0.15, -6.5), WOOD_DK)
	w.box(r, Vector3(9.0, 3.0, 0.1), Vector3(0, 2.4, -7.9), Color(0.12, 0.2, 0.18), false)
	w.box(r, Vector3(9.3, 0.12, 0.16), Vector3(0, 0.85, -7.85), WOOD, false)
	info["board"] = w.make_sign(r, "WELCOME TO HARBOR STATE\n(the 'university' part is new)", Vector3(0, 2.6, -7.83), Color(0.95, 0.98, 0.9), 34, 0.0, Color(0.05, 0.1, 0.08))
	w.box(r, Vector3(0.9, 1.1, 0.6), Vector3(-2.6, 0.85, -6.0), WOOD, true)   # podium
	w.make_sign(r, "Ⓗ", Vector3(-2.6, 1.1, -5.68), GOLD, 40, 0.0)
	_prop(r, "knight_figurine", Vector3(-2.75, 1.4, -6.05), Vector3(0.12, 0.25, 0.1), Color(0.7, 0.7, 0.75), 0.4)
	for x in [-8.2, 8.2]:
		for z in [-6.8, -1.0, 4.8]:
			column(w, r, Vector3(x, 0, z), 5.0)
	# 4 rows x 6 desks
	var i := 0
	for row in 4:
		for col in 6:
			var p := Vector3(-6.25 + col * 2.5, 0, -2.6 + row * 2.2)
			desk(w, r, p)
			info["seats"].append(p + Vector3(0, 0.05, 0.55))
			i += 1
	info["player_seat"] = 8   # second row, third desk
	w.box(r, Vector3(0.5, 0.02, 0.5), info["seats"][8] + Vector3(0, -0.03, 0), GOLD, false, 1.0)
	pennant(w, r, Vector3(-5.5, 3.4, -7.85), Color(0.2, 0.45, 0.95), "HERMES\nDELIVERS")
	pennant(w, r, Vector3(5.5, 3.4, -7.85), Color(0.85, 0.25, 0.25), "KNIGHTS OF\nTHE KEYBOARD")
	w.make_sign(r, "LECTURE HALL 101", Vector3(0, 4.3, -7.85), GOLD, 44, 0.0)
	w.make_sign(r, "Please do not feed the projector.", Vector3(7.0, 2.0, -7.85), Color(1, 1, 1), 18, 0.0)
	return info

## Computer lab (Annex B): desks with CampusOS screens, a server-rack shrine, posters.
static func lab(w: WorldBuilder, parent: Node3D, origin: Vector3) -> Dictionary:
	var r := shell(w, parent, origin, Vector3(16, 4.0, 13), Color(0.82, 0.86, 0.9), Color(0.3, 0.33, 0.4), "Computer Lab")
	var info := {"node": r, "seats": [], "prof": Vector3(0, 0, -4.8), "spawn": Vector3(0, 0.1, 5.2), "exit": Vector3(0, 0, 6.1)}
	w.box(r, Vector3(7.0, 2.2, 0.1), Vector3(0, 2.1, -6.4), Color(0.06, 0.08, 0.14), false)
	info["board"] = w.make_sign(r, "CampusOS 2.0 · sandbox ONLY\nallowlist: math statistics collections itertools csv", Vector3(0, 2.2, -6.33), CYAN, 26, 0.0, Color(0.0, 0.1, 0.15))
	# looks pass §4E: break up the identical desks (yaw +/-4 deg, +/-4 cm, three wood tints, props on 40%).
	# Seats stay on the exact grid (gameplay + agent bridge read them).
	var jr := RandomNumberGenerator.new()
	jr.seed = 7713
	var screens := [CYAN, Color("#7CFFB0"), Color("#FFD27C")]
	for row in 3:
		for col in 4:
			var p := Vector3(-4.8 + col * 3.2, 0, -2.6 + row * 2.6)
			var d := desk(w, r, p, 0.0, true, [0.94, 1.0, 1.06][jr.randi() % 3])
			d.rotation.y = deg_to_rad(jr.randf_range(-4.0, 4.0))
			d.position += Vector3(jr.randf_range(-0.04, 0.04), 0, jr.randf_range(-0.04, 0.04))
			var idx := row * 4 + col
			if idx != 5:
				var sc: Node3D = d.get_child(d.get_child_count() - 2)
				for c in sc.get_children():
					if c is MeshInstance3D:
						var sm := StandardMaterial3D.new()
						var scol: Color = screens[jr.randi() % 3] if idx % 6 != 3 else Color(0.05, 0.07, 0.09)
						sm.albedo_color = scol
						sm.emission_enabled = true
						sm.emission = scol
						sm.emission_energy_multiplier = 1.2 if idx % 6 != 3 else 0.0
						c.material_override = sm
			if jr.randf() < 0.4:
				var pid: String = ["cafe_togo_cup", "cafe_cup_saucer"][jr.randi() % 2]
				var pr := PropKit.make(pid, Vector3(0.09, 0.14, 0.09), Color(0.9, 0.9, 0.88), 14.0)
				pr.position = Vector3(jr.randf_range(-0.45, -0.3), 0.77, jr.randf_range(0.0, 0.15))
				d.add_child(pr)
			info["seats"].append(p + Vector3(0, 0.05, 0.55))
	InteriorDress.lab_posters(r)
	info["player_seat"] = 5
	w.box(r, Vector3(0.5, 0.02, 0.5), info["seats"][5] + Vector3(0, -0.03, 0), GOLD, false, 1.0)
	# the server-rack "shrine" (fictional KettleCloud spare)
	for k in 2:
		var x := 6.6 + k * 0.0
		w.box(r, Vector3(0.9, 2.2, 0.8), Vector3(x, 1.1, -4.6 + k * 1.0), Color(0.12, 0.12, 0.16))
		for j in 6:
			w.box(r, Vector3(0.7, 0.04, 0.02), Vector3(x, 0.4 + j * 0.3, -4.19 + k * 1.0), Color(0.3, 1.0, 0.5) if (j + k) % 3 else PINK, false, 2.0)
	w.make_sign(r, "THE MINOTAUR OF OFF-BY-ONE\nlives at index len(maze)", Vector3(-7.88, 2.4, -2.0), Color(1, 0.9, 0.6), 22, 90.0)
	w.make_sign(r, "COMPUTER LAB · ANNEX B\n(temporary since 1979)", Vector3(0, 3.55, -6.38), GOLD, 30, 0.0)
	return info

## Library + study commons: tall shelves, study tables, carrels, the Six Tongues shelf.
static func library(w: WorldBuilder, parent: Node3D, origin: Vector3) -> Dictionary:
	var r := shell(w, parent, origin, Vector3(18, 5.5, 15), Color(0.86, 0.8, 0.7), Color(0.5, 0.32, 0.22), "Library")
	var info := {"node": r, "seats": [], "prof": Vector3(0, 0, -3.2), "spawn": Vector3(0, 0.1, 6.0), "exit": Vector3(0, 0, 7.1)}
	for i in 4:
		shelf(w, r, Vector3(-6.0 + i * 4.0, 0, -7.2), 3.6, 0.0, 10 + i)
	shelf(w, r, Vector3(-8.75, 0, -1.5), 5.0, PI / 2, 21)
	shelf(w, r, Vector3(8.75, 0, -1.5), 5.0, -PI / 2, 22)
	# seminar table (the Composition class sits here)
	w.box(r, Vector3(6.0, 0.08, 2.0), Vector3(0, 0.76, -1.2), WOOD, true)
	for sx in [-2.7, 2.7]:
		w.box(r, Vector3(0.1, 0.74, 1.8), Vector3(sx, 0.37, -1.2), WOOD_DK, false)
	for k in 5:
		info["seats"].append(Vector3(-2.4 + k * 1.2, 0.05, 0.1))
		info["seats"].append(Vector3(-2.4 + k * 1.2, 0.05, -2.5))
	info["player_seat"] = 4
	w.box(r, Vector3(0.5, 0.02, 0.5), info["seats"][4] + Vector3(0, -0.03, 0), GOLD, false, 1.0)
	for k in 10:
		var s: Vector3 = info["seats"][k]
		w.box(r, Vector3(0.46, 0.46, 0.46), s + Vector3(0, 0.18, 0.18 if k % 2 == 0 else -0.18), Color(0.25, 0.3, 0.5), false)
	# study carrels along the right
	for k in 3:
		var p := Vector3(5.5, 0, 1.5 + k * 1.6)
		desk(w, r, p, -PI / 2)
		w.box(r, Vector3(0.05, 0.6, 0.7), p + Vector3(0.3, 1.05, 0), WOOD_DK, false)
	info["carrel"] = Vector3(5.0, 0, 3.1)
	info["tongues_shelf"] = Vector3(-6.0, 0, -6.4)
	# Six Tongues hexagon poster: six coloured spheres + a raven in a cap (our own drawing in boxes)
	var hx := Vector3(-6.0, 3.5, -6.98)
	var tc := [Color(0.95, 0.35, 0.2), Color(0.55, 0.7, 0.95), Color(0.6, 0.35, 0.85), Color(1.0, 0.95, 0.7), Color(0.12, 0.12, 0.14), Color(0.55, 0.38, 0.22)]
	for k in 6:
		var a := TAU * k / 6.0
		w.sphere(r, 0.16, hx + Vector3(cos(a) * 0.45, sin(a) * 0.45, 0), tc[k], 0.6)
	w.box(r, Vector3(0.22, 0.2, 0.08), hx, Color(0.08, 0.08, 0.1), false)
	w.box(r, Vector3(0.26, 0.04, 0.26), hx + Vector3(0, 0.13, 0), Color(0.08, 0.08, 0.1), false)
	w.make_sign(r, "THE SIX TONGUES SHELF", hx + Vector3(0, -0.75, 0.02), GOLD, 20, 0.0)
	w.make_sign(r, "QUIET PLEASE\n(the books are reading)", Vector3(0, 4.6, -6.98), Color(0.25, 0.15, 0.1), 30, 0.0, Color(1, 0.95, 0.85))
	w.make_sign(r, "LIBRARY + STUDY COMMONS", Vector3(0, 4.6, 7.48), GOLD, 34, 180.0)
	return info

## Counseling office (Annex B room 2, the old bank vault, honestly): couch, chair, desk, a cactus.
static func counselor(w: WorldBuilder, parent: Node3D, origin: Vector3) -> Dictionary:
	var r := shell(w, parent, origin, Vector3(8, 3.4, 7), Color(0.88, 0.84, 0.76), Color(0.42, 0.5, 0.42), "Counseling")
	var info := {"node": r, "seats": [Vector3(-1.6, 0.05, 0.6)], "prof": Vector3(1.6, 0, -0.6), "spawn": Vector3(0, 0.1, 2.4), "exit": Vector3(0, 0, 3.6)}
	info["player_seat"] = 0
	w.box(r, Vector3(2.0, 0.42, 0.85), Vector3(-1.6, 0.21, 0.4), Color(0.75, 0.55, 0.45))   # couch
	w.box(r, Vector3(2.0, 0.6, 0.22), Vector3(-1.6, 0.6, 0.0), Color(0.7, 0.5, 0.4), false)
	w.box(r, Vector3(0.7, 0.45, 0.7), Vector3(1.6, 0.22, -0.6), Color(0.35, 0.4, 0.55))       # her chair
	w.box(r, Vector3(1.6, 0.06, 0.7), Vector3(2.6, 0.75, -2.6), WOOD, true)                    # desk
	w.box(r, Vector3(0.06, 1.6, 2.4), Vector3(-3.95, 1.9, -1.0), Color(0.6, 0.85, 1.0), false, 0.5)   # window
	w.cyl(r, 0.12, 0.18, Vector3(-3.8, 1.18, -1.3), Color(0.75, 0.4, 0.25))   # pot
	w.cyl(r, 0.06, 0.32, Vector3(-3.8, 1.42, -1.3), Color(0.3, 0.6, 0.3))     # the cactus
	w.box(r, Vector3(0.6, 0.6, 0.06), Vector3(0, 2.5, -3.48), Color(1, 1, 1), false)          # the clock
	w.make_sign(r, "it's fine to be here", Vector3(0, 2.05, -3.46), Color(0.3, 0.3, 0.35), 16, 0.0, Color(1, 1, 1))
	w.box(r, Vector3(1.4, 0.04, 1.0), Vector3(0.1, 0.02, 0.0), Color(0.85, 0.7, 0.45), false)   # rug
	w.make_sign(r, "DR. SANDFORSON · COUNSELING\nwalk-ins welcome · tissues are free", Vector3(0, 2.9, 3.48), GOLD, 22, 180.0)
	w.make_sign(r, "(this used to be a bank vault.\nnow it holds feelings. less interest.)", Vector3(3.95, 2.2, 0.5), Color(0.25, 0.25, 0.3), 16, -90.0, Color(1, 1, 1))
	return info

## Dive Lab (the Maker Lab's back half): reclined rigs with halo headsets, the license board, Bram's bay.
static func dive_lab(w: WorldBuilder, parent: Node3D, origin: Vector3) -> Dictionary:
	var r := shell(w, parent, origin, Vector3(16, 4.5, 13), Color(0.95, 0.93, 0.86), Color(0.3, 0.28, 0.36), "Dive Lab")
	InteriorDress.dive_fill(r, Vector3(16, 4.5, 13))
	var info := {"node": r, "seats": [], "prof": Vector3(5.6, 0, -4.2), "spawn": Vector3(0, 0.1, 5.2), "exit": Vector3(0, 0, 6.1), "rigs": []}
	var wg := Color(1.0, 0.92, 0.6)
	for k in 4:
		var p := Vector3(-5.4 + k * 3.6, 0, -2.4)
		var rig := Node3D.new()
		rig.position = p
		r.add_child(rig)
		w.box(rig, Vector3(0.9, 0.35, 1.9), Vector3(0, 0.35, 0), Color(0.2, 0.2, 0.26), true)
		w.box(rig, Vector3(0.85, 0.12, 1.2), Vector3(0, 0.58, 0.25), Color(0.3, 0.3, 0.4), false)
		w.box(rig, Vector3(0.85, 0.8, 0.14), Vector3(0, 0.95, -0.55), Color(0.3, 0.3, 0.4), false, 0.0, Vector3(-25, 0, 0))
		var halo := w.cyl(rig, 0.34, 0.06, Vector3(0, 1.45, -0.72), wg, false, 2.0)
		halo.rotation_degrees.x = 65.0
		w.cyl(rig, 0.05, 1.4, Vector3(0, 0.7, -1.0), Color(0.6, 0.6, 0.65))
		w.make_sign(rig, "RIG %d" % (k + 1), Vector3(0, 0.62, 0.96), wg, 22, 0.0)
		info["rigs"].append(p + Vector3(0, 0, 1.3))
	info["seats"] = info["rigs"].duplicate()
	info["player_seat"] = 1
	# license board
	w.box(r, Vector3(7.5, 2.6, 0.1), Vector3(0, 2.3, -6.4), Color(0.1, 0.09, 0.16), false)
	info["board"] = w.make_sign(r, "DIVE LICENSE", Vector3(0, 2.4, -6.33), wg, 26, 0.0, Color(0.1, 0.05, 0.0))
	w.make_sign(r, "DIVE LAB · log out is ALWAYS one tap away", Vector3(0, 4.0, -6.38), GOLD, 30, 0.0)
	# Bram's repair bay
	w.box(r, Vector3(2.6, 0.9, 1.0), Vector3(6.2, 0.45, -4.6), Color(0.45, 0.4, 0.38))
	for k in 5:
		w.box(r, Vector3(0.25, 0.18, 0.25), Vector3(5.3 + k * 0.42, 1.0, -4.6), [CYAN, PINK, GOLD, Color(0.5, 1, 0.5), Color(1, 1, 1)][k], false, 1.0)
	_prop(r, "model_ship_built_starhawk", Vector3(6.3, 0.9, -4.2), Vector3(0.5, 0.15, 0.3), Color(0.8, 0.82, 0.9), -0.5)
	_prop(r, "practice_amp", Vector3(4.4, 0.0, -4.5), Vector3(0.4, 0.35, 0.25), Color(0.15, 0.15, 0.15), 0.3)
	w.make_sign(r, "BRAM'S REPAIR BAY\n'it worked when I left it'", Vector3(6.2, 2.4, -5.0), Color(1, 0.8, 0.5), 20, 0.0)
	w.make_sign(r, "Polly says: wrist clock ON.\nThe 23:45 does not wait for heroes.", Vector3(-7.88, 2.2, -1.0), Color(0.75, 0.6, 1.0), 20, 90.0)
	return info


## A prop from art-work (via PropKit; plain box fallback on web / --no-props).
static func _prop(r: Node3D, id: String, p: Vector3, size: Vector3, c: Color, rot_y := 0.0) -> void:
	var n := PropKit.make(id, size, c, 25.0)
	n.position = p
	n.rotation.y = rot_y
	r.add_child(n)
