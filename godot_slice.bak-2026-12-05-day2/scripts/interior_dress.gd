class_name InteriorDress
extends RefCounted
## Looks pass §4 (LOOKS_PASS_FIRST_DAY): interiors. Real floors/walls (CC0 PBR), trim, a proper
## 2.4 x 1.7 m rug, a warm desk lamp, a window sun spot + soft additive light shaft, clutter,
## original posters, and ceiling colliders so the third-person spring arm pulls in indoors.
## Visual only: no gameplay node, seat, marker or collider the agent bridge reads is moved.

static var sun_nodes: Array[Node3D] = []     # DayNight shows these by day only (not at Low)

static func _skin(holder: Node, m: Material) -> void:
	if holder == null:
		return
	for c in holder.get_children():
		if c is MeshInstance3D:
			(c as MeshInstance3D).material_override = m

static func _flat(c: Color, rough := 0.8, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emit
	return m

## Jules's apartment (WorldBuilder, y0 = FLOOR_Y). Called once from WorldBuilder after the rooms exist.
static func apartment(w: WorldBuilder, a: Node3D, y0: float) -> void:
	# wood floor over the whole unit (the bathroom tiles, kitchen and rugs sit just above it)
	var fl := w.box(a, Vector3(11.8, 0.01, 9.8), Vector3(0, y0 + 0.005, -9.0), Color("#8A6A47"), false)
	_skin(fl, PbrLib.material("wood_floor_worn", Color("#8A6A47"), 2.0))
	# bedroom rug: 2.4 x 1.7 m dusty blue-grey under the bed foot and the desk chair
	var rug := w.box(a, Vector3(2.4, 0.012, 1.7), Vector3(-3.9, y0 + 0.012, -11.35), Color("#6F7F92"), false)
	var rm := _flat(Color("#6F7F92"), 0.95)
	_skin(rug, rm)
	# baseboards (0.10 x 0.018, #F2EBDD) along the bedroom and the main walls
	var bb := _flat(Color("#F2EBDD"), 0.55)
	for seg in [[Vector3(4.4, 0.1, 0.018), Vector3(-3.75, y0 + 0.05, -13.89)], [Vector3(0.018, 0.1, 4.4), Vector3(-5.89, y0 + 0.05, -11.75)],
			[Vector3(0.018, 0.1, 4.4), Vector3(-1.585, y0 + 0.05, -11.75)], [Vector3(2.6, 0.1, 0.018), Vector3(-4.65, y0 + 0.05, -9.585)],
			[Vector3(0.018, 0.1, 5.4), Vector3(-5.89, y0 + 0.05, -6.8)], [Vector3(0.018, 0.1, 6.4), Vector3(5.89, y0 + 0.05, -7.3)]]:
		_skin(w.box(a, seg[0], seg[1], Color("#F2EBDD"), false), bb)
	# desk lamp: shade glows #F6D9A5, light #FFC58A, energy 1.2, range 3.5, no shadow
	w.cyl(a, 0.07, 0.03, Vector3(-5.35, y0 + 0.855, -13.35), Color(0.15, 0.14, 0.13))
	w.cyl(a, 0.012, 0.36, Vector3(-5.35, y0 + 1.03, -13.35), Color(0.15, 0.14, 0.13))
	var shade := w.cyl(a, 0.11, 0.14, Vector3(-5.35, y0 + 1.25, -13.35), Color("#F6D9A5"))
	_skin(shade, _flat(Color("#F6D9A5"), 0.7, 1.6))
	var lamp := OmniLight3D.new()
	lamp.light_color = Color("#FFC58A")
	lamp.light_energy = 1.2
	lamp.omni_range = 3.5
	lamp.shadow_enabled = false
	lamp.position = Vector3(-5.35, y0 + 1.15, -13.3)
	a.add_child(lamp)
	# window sun: SpotLight3D #FFD9A0 (the room's only shadow-casting light) + additive light shaft
	var win := Vector3(-4.6, y0 + 2.25, -13.7)
	var tgt := Vector3(-3.9, y0, -11.2)
	var sp := SpotLight3D.new()
	sp.light_color = Color("#FFD9A0")
	sp.light_energy = 6.0
	sp.spot_range = 6.0
	sp.spot_angle = 32.0
	sp.spot_angle_attenuation = 1.0
	sp.shadow_enabled = PbrLib.pick_quality() == "high" and not DayNight.software_gpu()
	a.add_child(sp)
	sp.position = win
	sp.look_at_from_position(win, tgt, Vector3.UP)
	sun_nodes.append(sp)
	var shaft := MeshInstance3D.new()
	var pm := PrismMesh.new()
	pm.size = Vector3(1.4, win.distance_to(tgt), 0.9)
	shaft.mesh = pm
	var smat := StandardMaterial3D.new()
	smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	smat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	smat.albedo_color = Color(1.0, 0.85, 0.6, 0.03)
	smat.cull_mode = BaseMaterial3D.CULL_DISABLED
	smat.disable_receive_shadows = true
	shaft.material_override = smat
	shaft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(shaft)
	var mid := (win + tgt) * 0.5
	var dir := (win - tgt).normalized()       # prism apex points at the window
	var x := dir.cross(Vector3.FORWARD).normalized() if absf(dir.dot(Vector3.FORWARD)) < 0.99 else Vector3.RIGHT
	shaft.transform = Transform3D(Basis(x, dir, x.cross(dir)).orthonormalized(), mid)
	sun_nodes.append(shaft)
	# clutter (visual only): laundry basket, book stacks, hoodie on the chair, slippers, cups, fairy lights
	var rng := RandomNumberGenerator.new()
	rng.seed = 4511
	w.box(a, Vector3(0.5, 0.42, 0.36), Vector3(-5.55, y0 + 0.21, -10.2), Color("#C9B48A"), false)          # laundry basket
	w.box(a, Vector3(0.46, 0.08, 0.32), Vector3(-5.55, y0 + 0.44, -10.2), Color("#5B6B8C"), false)          # clothes on top
	for k in 3:   # book stacks on the floor by the wall
		for j in rng.randi_range(3, 6):
			var bc: Color = [Color("#7A2E4A"), Color("#2F4A6B"), Color("#B08A2E"), Color("#3B5E3A"), Color("#C9B48A")][rng.randi() % 5]
			var bk := w.box(a, Vector3(rng.randf_range(0.17, 0.24), 0.035, rng.randf_range(0.23, 0.3)), Vector3(-5.7 + k * 0.32, y0 + 0.02 + j * 0.037, -9.85), bc, false)
			bk.rotation.y = rng.randf_range(-0.25, 0.25)
	w.box(a, Vector3(0.48, 0.32, 0.1), Vector3(-4.6, y0 + 0.7, -12.08), Color("#3E4A5C"), false)            # hoodie over the chair
	for sx in [-0.09, 0.09]:
		w.box(a, Vector3(0.1, 0.05, 0.26), Vector3(-2.2 + sx, y0 + 0.025, -10.75), Color("#9C5B45"), false)  # slippers
	for c in [["cafe_togo_cup", Vector3(-3.95, y0 + 0.84, -13.0)], ["cafe_cup_saucer", Vector3(-5.05, y0 + 0.84, -12.95)]]:
		var p := PropKit.make(c[0], Vector3(0.09, 0.15, 0.09), Color(0.9, 0.9, 0.88), 12.0)
		p.position = c[1]
		a.add_child(p)
	var fair := _flat(Color("#FFD9A0"), 0.5, 2.0)
	for k in 12:   # string of fairy lights along the back wall top
		var b := w.sphere(a, 0.025, Vector3(-5.8 + k * 0.38, y0 + 2.45 - 0.06 * sin(k * 0.9), -13.86), Color("#FFD9A0"), 2.0)
		b.material_override = fair
	PosterPass.quad(a, "poster_starhawk_open_mic_1024x1408.png", Vector3(-1.59, y0 + 1.55, -12.3), Vector3.LEFT, Vector2(0.6, 0.84), Rect2(0, 0, 1, 1), 0.0, 30.0)

## Academy rooms: real floor/wall surfaces per room (LOOKS_PASS §4C), a chair rail, and a ceiling collider.
static func room(w: WorldBuilder, r: Node3D, size: Vector3, title: String, floor_holder: Node, wall_holders: Array) -> void:
	var walls := {"Computer Lab": Color("#D5DBE0"), "Lecture Hall": Color("#E4DACA"), "Dive Lab": Color("#D5DBE0")}
	var floors := {"Computer Lab": ["concrete_floor_worn_001", Color("#6B7078"), 3.0], "Lecture Hall": ["rectangular_parquet", Color("#7A5A3A"), 2.25],
		"Library": ["rectangular_parquet", Color("#7A5A3A"), 2.25], "Dive Lab": ["concrete_floor_worn_001", Color("#8B9198"), 3.0]}
	var f: Array = floors.get(title, ["concrete_floor_worn_001", Color("#8A8780"), 3.0])
	_skin(floor_holder, PbrLib.material(f[0], f[1], f[2]))
	var wc: Color = walls.get(title, Color("#DDD3C2"))
	var wm := PbrLib.material("white_plaster_02", wc, 2.0)
	for h in wall_holders:
		_skin(h, wm)
	# chair rail at 0.9 m (#3B2C22) on the side and back walls
	var W := size.x
	var D := size.z
	var rail := _flat(Color("#3B2C22"), 0.6)
	for seg in [[Vector3(W, 0.05, 0.03), Vector3(0, 0.9, -D / 2 + 0.015)], [Vector3(0.03, 0.05, D), Vector3(-W / 2 + 0.015, 0.9, 0)], [Vector3(0.03, 0.05, D), Vector3(W / 2 - 0.015, 0.9, 0)]]:
		_skin(w.box(r, seg[0], seg[1], Color("#3B2C22"), false), rail)
	# ceiling collider: the camera spring arm stops here instead of popping above the room
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(W + 0.4, 0.2, D + 0.4)
	cs.shape = bs
	sb.add_child(cs)
	sb.position = Vector3(0, size.y + 0.1, 0)
	r.add_child(sb)

## Lab posters (original, §4F)
static func lab_posters(r: Node3D) -> void:
	PosterPass.quad(r, "poster_athena_study_hall_1024x1408.png", Vector3(-7.97, 1.6, 2.2), Vector3.RIGHT, Vector2(0.6, 0.84), Rect2(0, 0, 1, 1), 0.0, 30.0)
	PosterPass.quad(r, "poster_knights_of_the_keyboard_1024x1408.png", Vector3(-7.97, 1.6, 3.6), Vector3.RIGHT, Vector2(0.6, 0.84), Rect2(0, 0, 1, 1), 0.0, 30.0)
	PosterPass.quad(r, "poster_prometheus_fire_safety_1024x1408.png", Vector3(7.97, 1.6, 2.8), Vector3.LEFT, Vector2(0.6, 0.84), Rect2(0, 0, 1, 1), 0.0, 30.0)
	PosterPass.quad(r, "poster_lost_dragon_small_1024x1408.png", Vector3(4.6, 1.7, -6.47), Vector3.BACK, Vector2(0.6, 0.84), Rect2(0, 0, 1, 1), 0.0, 30.0)

## Dive Lab was reading dim and flat (PBR concrete + empty walls, only the shell's 1.1-energy omnis).
## Cool fluorescent fill (spec 4C/4E) plus two high windows with no-shadow spots so the room matches the Computer Lab.
static func dive_fill(r: Node3D, size: Vector3) -> void:
	for c in r.get_children():
		if c is OmniLight3D:
			var ol := c as OmniLight3D
			ol.light_color = Color("#E8F2FF")
			ol.light_energy = 2.0
			ol.omni_range = maxf(ol.omni_range, 14.0)
	var fill := OmniLight3D.new()
	fill.light_color = Color("#E8F2FF")
	fill.light_energy = 1.6
	fill.omni_range = 14.0
	fill.shadow_enabled = false
	fill.position = Vector3(0, 2.6, 0)
	r.add_child(fill)
	var W := size.x
	var H := size.y
	var pane := _flat(Color("#C8DEFF"), 0.15, 0.9)
	pane.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pane.albedo_color = Color(0.75, 0.86, 1.0, 0.55)
	for z in [-3.2, 1.2]:
		var win := Vector3(-W / 2 + 0.06, 2.55, z)
		var glass := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.06, 1.8, 1.6)
		glass.mesh = box
		glass.material_override = pane
		glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		glass.position = win
		r.add_child(glass)
		# casing
		var case_m := _flat(Color("#F2EBDD"), 0.55)
		var cases: Array = [
			[Vector3(0.08, 1.9, 0.06), win + Vector3(0, 0, -0.83)],
			[Vector3(0.08, 1.9, 0.06), win + Vector3(0, 0, 0.83)],
			[Vector3(0.08, 0.07, 1.72), win + Vector3(0, 0.95, 0)],
			[Vector3(0.10, 0.08, 1.72), win + Vector3(0.02, -0.95, 0)],
		]
		for item in cases:
			var casing := MeshInstance3D.new()
			var cb := BoxMesh.new()
			cb.size = item[0]
			casing.mesh = cb
			casing.material_override = case_m
			casing.position = item[1]
			casing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			r.add_child(casing)
		var sp := SpotLight3D.new()
		sp.light_color = Color("#E8F2FF")
		sp.light_energy = 5.0
		sp.spot_range = 10.0
		sp.spot_angle = 38.0
		sp.spot_angle_attenuation = 1.0
		sp.shadow_enabled = false
		r.add_child(sp)
		var tgt := Vector3(2.0, 0.3, z + 0.8)
		sp.position = win
		sp.look_at_from_position(win, tgt, Vector3.UP)
		sun_nodes.append(sp)    # DayNight hides at night / Low, same as the apartment shaft
