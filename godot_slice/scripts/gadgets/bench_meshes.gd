class_name BenchMeshes
extends RefCounted
## High-fidelity procedural chemistry/maker workbench and upgraded Book Scanner.
## Original procedural code (ArtKit merged meshes + StandardMaterial3D + CC0 Poly Haven wood via PbrLib).

static var _tex_cache := {}

# ---------- materials ----------
static func wood_mat(col := Color("#7A5230"), tile := 1.1) -> StandardMaterial3D:
	if PbrLib.enabled():
		return PbrLib.material("wooden_planks", col, tile)
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = 0.72
	return m

static func metal_mat(col: Color, metallic := 0.82, rough := 0.32) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.metallic = metallic
	m.roughness = rough
	return m

static func vc_metal(metallic := 0.78, rough := 0.35) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.metallic = metallic
	m.roughness = rough
	return m

static func vc_matte(rough := 0.78) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = rough
	return m

static func glass_mat(tint := Color(0.88, 0.95, 0.99, 0.30), rough := 0.14) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = tint
	m.roughness = rough
	m.metallic = 0.08
	m.rim_enabled = true
	m.rim = 0.45
	m.rim_tint = 0.65
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

static func vc_liquid_mat(alpha := 0.74, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(1, 1, 1, alpha)
	m.roughness = 0.10
	m.rim_enabled = true
	m.rim = 0.30
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = Color(0.3, 0.85, 0.95)
		m.emission_energy_multiplier = emit
	return m

static func emit_mat(col: Color, energy := 2.0, alpha := 1.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(col.r, col.g, col.b, alpha)
	if alpha < 0.99:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.emission_enabled = true
	m.emission = col
	m.emission_energy_multiplier = energy
	m.roughness = 0.25
	return m

static func _box(parent: Node3D, size: Vector3, pos: Vector3, mat: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	mi.position = pos
	mi.rotation = rot
	parent.add_child(mi)
	return mi

static func _cyl(parent: Node3D, r: float, h: float, pos: Vector3, mat: Material, r_top := -1.0, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.bottom_radius = r
	cm.top_radius = r if r_top < 0.0 else r_top
	cm.height = h
	cm.radial_segments = 14
	mi.mesh = cm
	mi.material_override = mat
	mi.position = pos
	mi.rotation = rot
	parent.add_child(mi)
	return mi

# ---------- procedural textures ----------
static func _pegboard_tex() -> ImageTexture:
	if _tex_cache.has("pegboard"):
		return _tex_cache["pegboard"]
	var w := 256
	var h := 128
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	var base := Color("#B88958")
	img.fill(base)
	for y in h:
		var grain := sin(float(y) * 0.45) * 0.025 + sin(float(y) * 1.3) * 0.012
		for x in w:
			var c := Color(base.r + grain, base.g + grain * 0.85, base.b + grain * 0.6, 1.0)
			img.set_pixel(x, y, c)
	# perforated peg holes
	var step := 12
	for gy in range(8, h - 6, step):
		for gx in range(8, w - 6, step):
			for dy in range(-2, 3):
				for dx in range(-2, 3):
					var d2 := dx * dx + dy * dy
					if d2 <= 3:
						img.set_pixel(gx + dx, gy + dy, Color(0.18, 0.12, 0.07, 1.0))
					elif d2 <= 5 and dy > 0:
						img.set_pixel(gx + dx, gy + dy, Color(0.55, 0.39, 0.23, 1.0))
	var tex := ImageTexture.create_from_image(img)
	_tex_cache["pegboard"] = tex
	return tex

static func _label_tex(key: String, band_col: Color, lines: int) -> ImageTexture:
	if _tex_cache.has(key):
		return _tex_cache[key]
	var w := 96
	var h := 64
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0.95, 0.92, 0.84, 1.0))
	# thin border + hazard/category band
	for x in w:
		for y in [0, 1, h - 2, h - 1]:
			img.set_pixel(x, y, Color(0.28, 0.24, 0.20, 1.0))
		for y in range(2, 10):
			img.set_pixel(x, y, band_col)
	for y in h:
		for x in [0, 1, w - 2, w - 1]:
			img.set_pixel(x, y, Color(0.28, 0.24, 0.20, 1.0))
	# crisp faux-text glyph bars
	var rng := RandomNumberGenerator.new()
	rng.seed = key.hash()
	for li in lines:
		var ly := 18 + li * 14
		var x := 10
		while x < w - 14:
			var gw := rng.randi_range(4, 11)
			for gx in range(x, mini(x + gw, w - 10)):
				for gy in range(ly, mini(ly + 4, h - 6)):
					if (gx + gy) % 2 == 0 or gy == ly + 1:
						img.set_pixel(gx, gy, Color(0.14, 0.13, 0.14, 1.0))
			x += gw + rng.randi_range(3, 6)
	var tex := ImageTexture.create_from_image(img)
	_tex_cache[key] = tex
	return tex

static func _page_tex(key: String, has_diagram := true) -> ImageTexture:
	if _tex_cache.has(key):
		return _tex_cache[key]
	var w := 128
	var h := 160
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0.96, 0.94, 0.87, 1.0))
	# margin + ruled lines + paragraph blocks
	for y in range(12, h - 10, 8):
		for x in range(10, w - 10):
			img.set_pixel(x, y, Color(0.84, 0.85, 0.88, 1.0))
	var rng := RandomNumberGenerator.new()
	rng.seed = key.hash()
	# title bar
	for y in range(14, 21):
		for x in range(14, 78):
			img.set_pixel(x, y, Color(0.18, 0.22, 0.28, 1.0))
	for row in range(28, h - 16, 10):
		if has_diagram and row >= 72 and row <= 116:
			continue
		var end_x := w - rng.randi_range(14, 34)
		var x := 14
		while x < end_x:
			var wl := rng.randi_range(5, 15)
			for gx in range(x, mini(x + wl, end_x)):
				img.set_pixel(gx, row, Color(0.22, 0.21, 0.20, 1.0))
				img.set_pixel(gx, row + 1, Color(0.28, 0.27, 0.26, 1.0))
			x += wl + 3
	if has_diagram:
		# neat technical sketch box (flask / circuit)
		for x in range(26, 102):
			img.set_pixel(x, 74, Color(0.25, 0.35, 0.45, 1.0))
			img.set_pixel(x, 114, Color(0.25, 0.35, 0.45, 1.0))
		for y in range(74, 115):
			img.set_pixel(26, y, Color(0.25, 0.35, 0.45, 1.0))
			img.set_pixel(102, y, Color(0.25, 0.35, 0.45, 1.0))
		for t in 36:
			var px := 34 + t * 2
			var py := 94 + int(sin(float(t) * 0.35) * 12.0)
			for dy in [-1, 0, 1]:
				img.set_pixel(px, py + dy, Color(0.18, 0.48, 0.65, 1.0))
	var tex := ImageTexture.create_from_image(img)
	_tex_cache[key] = tex
	return tex

static func _tex_mat(tex: Texture2D, rough := 0.72) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = tex
	m.roughness = rough
	return m

# ---------- bench + pegboard + arm lamp + chemistry set ----------
static func build_bench(bench: Node3D) -> Dictionary:
	var wmat := wood_mat(Color("#7C5331"), 1.15)
	var wdark := wood_mat(Color("#5E3D22"), 1.2)
	var brass := vc_metal(0.85, 0.30)
	var metal := vc_metal(0.76, 0.36)
	var matte := vc_matte(0.76)
	var glass := glass_mat(Color(0.86, 0.95, 0.99, 0.30), 0.13)
	var amber_glass := glass_mat(Color(0.55, 0.24, 0.06, 0.62), 0.15)
	var tubing_mat := glass_mat(Color(0.84, 0.90, 0.94, 0.46), 0.28)

	# 1. Worn wood benchtop (1.44 x 0.055 x 0.66, top at y = 0.88)
	_box(bench, Vector3(1.44, 0.055, 0.66), Vector3(0, 0.8525, 0), wmat)
	# bench body / drawer carcass
	_box(bench, Vector3(1.34, 0.22, 0.58), Vector3(0, 0.715, 0), wdark)
	# 4 heavy legs + lower shelf
	for dx in [-0.64, 0.64]:
		for dz in [-0.26, 0.26]:
			_box(bench, Vector3(0.065, 0.84, 0.065), Vector3(dx, 0.42, dz), wdark)
	_box(bench, Vector3(1.32, 0.032, 0.54), Vector3(0, 0.20, 0), wmat)
	# 3 beveled drawers along +Z (facing the room) + brass cup-pull handles
	var bkit := ArtKit.new()
	for i in 3:
		var dx := -0.42 + float(i) * 0.42
		_box(bench, Vector3(0.38, 0.16, 0.024), Vector3(dx, 0.715, 0.295), wmat)
		# brass cup pull + escutcheon
		bkit.box(Vector3(dx, 0.72, 0.312), Vector3(0.085, 0.028, 0.012), Color("#C69A40"))
		bkit.cyl(Vector3(dx, 0.706, 0.318), 0.024, 0.018, Color("#B48832"), 8)
	bkit.commit(bench, brass)

	# 2. Pegboard mounted on the west wall (local -Z, cleanly below unpacking's shelf at y=1.45)
	var peg_z := -0.33
	var peg_y := 1.15
	_box(bench, Vector3(1.14, 0.46, 0.022), Vector3(0.04, peg_y, peg_z), _tex_mat(_pegboard_tex(), 0.78))
	# wood frame trim around pegboard
	_box(bench, Vector3(1.18, 0.024, 0.032), Vector3(0.04, peg_y + 0.23, peg_z), wdark)
	_box(bench, Vector3(1.18, 0.024, 0.032), Vector3(0.04, peg_y - 0.23, peg_z), wdark)
	_box(bench, Vector3(0.024, 0.48, 0.032), Vector3(-0.54, peg_y, peg_z), wdark)
	_box(bench, Vector3(0.024, 0.48, 0.032), Vector3(0.62, peg_y, peg_z), wdark)

	# Hanging tools on pegboard (hooks, clamp, pliers, spatula/wrench)
	var pmetal := ArtKit.new()
	for hx in [-0.36, -0.14, 0.08, 0.32]:
		pmetal.tube(Vector3(hx, peg_y + 0.14, peg_z + 0.01), Vector3(hx, peg_y + 0.14, peg_z + 0.05), 0.005, Color("#9A9FA6"), 6)
		pmetal.tube(Vector3(hx, peg_y + 0.14, peg_z + 0.05), Vector3(hx, peg_y + 0.16, peg_z + 0.055), 0.005, Color("#9A9FA6"), 6)
	# hanging retort clamp at x = -0.36
	pmetal.tube(Vector3(-0.36, peg_y + 0.13, peg_z + 0.035), Vector3(-0.36, peg_y - 0.05, peg_z + 0.035), 0.007, Color("#4D5258"), 6)
	pmetal.cyl(Vector3(-0.36, peg_y + 0.04, peg_z + 0.035), 0.026, 0.014, Color("#3E4348"), 10)
	pmetal.box(Vector3(-0.36, peg_y - 0.05, peg_z + 0.035), Vector3(0.03, 0.035, 0.022), Color("#585E66"))
	# hanging pliers at x = -0.14
	pmetal.tube(Vector3(-0.14, peg_y + 0.13, peg_z + 0.032), Vector3(-0.16, peg_y + 0.03, peg_z + 0.032), 0.007, Color("#4A515B"), 6)
	pmetal.tube(Vector3(-0.14, peg_y + 0.13, peg_z + 0.032), Vector3(-0.12, peg_y + 0.03, peg_z + 0.032), 0.007, Color("#4A515B"), 6)
	pmetal.tube(Vector3(-0.155, peg_y + 0.03, peg_z + 0.032), Vector3(-0.175, peg_y - 0.10, peg_z + 0.032), 0.009, Color("#294162"), 6)
	pmetal.tube(Vector3(-0.125, peg_y + 0.03, peg_z + 0.032), Vector3(-0.105, peg_y - 0.10, peg_z + 0.032), 0.009, Color("#294162"), 6)
	# hanging wrench / caliper at x = 0.32
	pmetal.tube(Vector3(0.32, peg_y + 0.13, peg_z + 0.032), Vector3(0.32, peg_y - 0.08, peg_z + 0.032), 0.008, Color("#889099"), 6)
	pmetal.box(Vector3(0.32, peg_y - 0.09, peg_z + 0.032), Vector3(0.038, 0.026, 0.01), Color("#7D858E"))
	pmetal.commit(bench, metal)

	# Coiled clear PVC tubing hanging at x = 0.08
	var tkit := ArtKit.new()
	var coil_c := Vector3(0.08, peg_y + 0.03, peg_z + 0.038)
	var segs := 18
	for ring in 2:
		var rad := 0.095 + float(ring) * 0.012
		var zoff := float(ring) * 0.014
		for s in segs:
			var a0 := TAU * float(s) / segs
			var a1 := TAU * float(s + 1) / segs
			var p0 := coil_c + Vector3(cos(a0) * rad, sin(a0) * rad * 1.15, zoff)
			var p1 := coil_c + Vector3(cos(a1) * rad, sin(a1) * rad * 1.15, zoff)
			tkit.tube(p0, p1, 0.0065, Color(0.92, 0.96, 1.0), 6)
	tkit.commit(bench, tubing_mat, false)

	# 3. Articulated arm desk lamp at back-right corner (local x = 0.62, z = -0.22)
	var lkit := ArtKit.new()
	var lamp_base := Vector3(0.62, 0.88, -0.22)
	var lamp_elbow := Vector3(0.70, 1.14, -0.18)
	var lamp_head := Vector3(0.50, 1.30, -0.08)
	lkit.cyl(lamp_base, 0.048, 0.022, Color("#24262A"), 12)
	lkit.tube(lamp_base + Vector3(-0.012, 0.02, 0), lamp_elbow + Vector3(-0.012, 0, 0), 0.007, Color("#2F3238"), 6)
	lkit.tube(lamp_base + Vector3(0.012, 0.02, 0), lamp_elbow + Vector3(0.012, 0, 0), 0.007, Color("#2F3238"), 6)
	lkit.cyl(lamp_elbow + Vector3(0, -0.012, 0), 0.018, 0.024, Color("#60656E"), 8)
	lkit.tube(lamp_elbow, lamp_head, 0.008, Color("#2F3238"), 6)
	lkit.commit(bench, metal)
	# Lamp shade + glowing warm bulb + cheap SpotLight3D (no shadows)
	var shade := _cyl(bench, 0.085, 0.11, lamp_head + Vector3(-0.04, -0.04, 0.02), metal_mat(Color("#2B2E33"), 0.5, 0.42), 0.026, Vector3(0.25, 0, -0.58))
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var bulb := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.024
	sm.height = 0.048
	bulb.mesh = sm
	bulb.material_override = emit_mat(Color("#FFE4B0"), 2.8)
	bulb.position = lamp_head + Vector3(-0.06, -0.07, 0.03)
	bench.add_child(bulb)
	var lamp_light := SpotLight3D.new()
	lamp_light.position = lamp_head + Vector3(-0.08, -0.08, 0.04)
	lamp_light.light_color = Color("#FFD29D")
	lamp_light.light_energy = 1.15
	lamp_light.spot_range = 2.8
	lamp_light.spot_angle = 56.0
	lamp_light.shadow_enabled = false
	bench.add_child(lamp_light)
	lamp_light.look_at_from_position(lamp_light.position, Vector3(-0.15, 0.90, 0.04), Vector3.UP)

	# 4. Always-present benchtop lab dressing (bottles with label quads, wash bottle, dropper, mortar, goggles, notebook, tongs/spatulas/brush)
	var dress_matte := ArtKit.new()
	var dress_metal := ArtKit.new()
	var dress_glass := ArtKit.new()
	var dress_liq := ArtKit.new()
	var y_top := 0.88

	# White ceramic mortar & pestle (front center-left)
	var mp := Vector3(-0.02, y_top, 0.19)
	dress_matte.cyl(mp, 0.042, 0.058, Color("#EAE6DC"), 12, 0.062)
	dress_matte.cyl(mp + Vector3(0, 0.048, 0), 0.052, 0.012, Color("#D6D0C4"), 12, 0.056)
	dress_matte.tube(mp + Vector3(-0.01, 0.03, 0), mp + Vector3(0.055, 0.105, -0.015), 0.012, Color("#F2EFE6"), 8)

	# Test tube brush beside mortar
	dress_metal.tube(Vector3(-0.22, y_top + 0.012, 0.21), Vector3(-0.10, y_top + 0.012, 0.18), 0.0025, Color("#8E959E"), 6)
	dress_matte.tube(Vector3(-0.23, y_top + 0.014, 0.215), Vector3(-0.155, y_top + 0.014, 0.195), 0.014, Color("#C6B499"), 8)

	# Crucible tongs + two metal spatulas (front center)
	dress_metal.tube(Vector3(0.07, y_top + 0.006, 0.24), Vector3(0.18, y_top + 0.006, 0.20), 0.004, Color("#98A0AA"), 6)
	dress_metal.tube(Vector3(0.07, y_top + 0.006, 0.22), Vector3(0.18, y_top + 0.006, 0.215), 0.004, Color("#98A0AA"), 6)
	dress_metal.tube(Vector3(0.22, y_top + 0.005, 0.245), Vector3(0.35, y_top + 0.005, 0.245), 0.0035, Color("#B0B7C0"), 6)
	dress_metal.tube(Vector3(0.23, y_top + 0.005, 0.268), Vector3(0.36, y_top + 0.005, 0.268), 0.0035, Color("#A4ACB6"), 6)

	# Open lab notebook on far right (x = 0.56, z = 0.10)
	var nb_pos := Vector3(0.56, y_top + 0.012, 0.12)
	dress_matte.box_yaw(nb_pos + Vector3(0, -0.006, 0), Vector3(0.24, 0.010, 0.17), Color("#262D38"), -0.18)
	var nb_page := _box(bench, Vector3(0.22, 0.006, 0.155), nb_pos + Vector3(0, 0.002, 0), _tex_mat(_page_tex("lab_notebook", true), 0.82), Vector3(0, -0.18, 0))
	nb_page.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Safety goggles (front-right, beside notebook)
	var gg := Vector3(0.56, y_top + 0.022, 0.25)
	dress_glass.box_yaw(gg, Vector3(0.12, 0.044, 0.042), Color(0.88, 0.95, 1.0), 0.22)
	dress_matte.box_yaw(gg + Vector3(0, 0.022, 0), Vector3(0.125, 0.008, 0.046), Color("#58616B"), 0.22)
	dress_matte.box_yaw(gg + Vector3(0, -0.022, 0), Vector3(0.125, 0.008, 0.046), Color("#58616B"), 0.22)

	# Reagent bottles along back-right (clear glass + labeled quads + amber dropper + blue-cap wash bottle)
	var bottle_specs := [
		[Vector3(0.24, y_top, -0.22), 0.036, 0.12, "lbl_hcl", Color("#C94A38")],
		[Vector3(0.34, y_top, -0.22), 0.036, 0.12, "lbl_naoh", Color("#3A78B8")],
		[Vector3(0.52, y_top, -0.20), 0.034, 0.115, "lbl_eth", Color("#4A9460")],
	]
	for bs in bottle_specs:
		var bp: Vector3 = bs[0]
		var br: float = bs[1]
		var bh: float = bs[2]
		dress_glass.cyl(bp, br, bh, Color(0.92, 0.97, 1.0), 12)
		dress_glass.cyl(bp + Vector3(0, bh, 0), br * 0.45, 0.028, Color(0.92, 0.97, 1.0), 10)
		dress_glass.cyl(bp + Vector3(0, bh + 0.026, 0), br * 0.56, 0.016, Color(0.95, 0.98, 1.0), 10)
		dress_liq.cyl(bp + Vector3(0, 0.006, 0), br * 0.86, bh * 0.65, Color(0.86, 0.92, 0.96), 10)
		var lq := _box(bench, Vector3(br * 1.35, bh * 0.48, 0.003), bp + Vector3(0, bh * 0.48, br + 0.002), _tex_mat(_label_tex(bs[3], bs[4], 3), 0.85))
		lq.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Amber dropper bottle ("Indicator")
	var drp := Vector3(0.43, y_top, -0.15)
	_cyl(bench, 0.024, 0.085, drp + Vector3(0, 0.0425, 0), amber_glass)
	dress_matte.cyl(drp + Vector3(0, 0.085, 0), 0.013, 0.024, Color("#1D1F22"), 10)
	dress_matte.cyl(drp + Vector3(0, 0.109, 0), 0.008, 0.022, Color("#24262A"), 8)
	var dlq := _box(bench, Vector3(0.036, 0.040, 0.003), drp + Vector3(0, 0.044, 0.026), _tex_mat(_label_tex("lbl_ind", Color("#D49B32"), 2), 0.85))
	dlq.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Translucent white wash bottle with curved blue spout
	var wb := Vector3(0.44, y_top, -0.23)
	dress_matte.cyl(wb, 0.032, 0.135, Color("#E7ECF0"), 12)
	dress_matte.cyl(wb + Vector3(0, 0.135, 0), 0.016, 0.024, Color("#225BB5"), 10)
	dress_matte.tube(wb + Vector3(0, 0.155, 0), wb + Vector3(-0.022, 0.195, 0.012), 0.0045, Color("#225BB5"), 6)
	dress_matte.tube(wb + Vector3(-0.022, 0.195, 0.012), wb + Vector3(-0.044, 0.184, 0.022), 0.0035, Color("#225BB5"), 6)

	# Graduated cylinders + small beakers
	dress_glass.cyl(Vector3(0.14, y_top, -0.22), 0.016, 0.14, Color(0.90, 0.96, 1.0), 10)
	dress_glass.cyl(Vector3(0.19, y_top, -0.22), 0.021, 0.18, Color(0.90, 0.96, 1.0), 10)
	for bkr in [[Vector3(0.09, y_top, 0.16), 0.022, 0.048], [Vector3(0.15, y_top, 0.16), 0.028, 0.062], [Vector3(0.22, y_top, 0.17), 0.036, 0.082]]:
		dress_glass.cyl(bkr[0], bkr[1], bkr[2], Color(0.90, 0.96, 1.0), 12, -1.0, false)

	dress_matte.commit(bench, matte)
	dress_metal.commit(bench, metal)
	dress_glass.commit(bench, glass, false)
	dress_liq.commit(bench, vc_liquid_mat(0.55), false)

	# 5. Chemistry Set Rig (left half of bench: local x = -0.66 .. -0.02)
	var chem := _build_chem_rig(bench, wdark, metal, brass, matte, glass, tubing_mat)

	# 6. Upgraded Book Scanner (right-center of bench: local x = 0.30, z = 0.03, scale 0.76)
	var scan := _build_scanner(bench, metal, brass, matte)

	var out := {"lamp_light": lamp_light}
	out.merge(chem)
	out.merge(scan)
	return out

static func _build_chem_rig(bench: Node3D, wdark: Material, metal: Material, brass: Material, matte: Material, glass: Material, tubing_mat: Material) -> Dictionary:
	var rig := Node3D.new()
	rig.name = "ChemistrySet"
	bench.add_child(rig)
	var y_top := 0.88

	var iron := ArtKit.new()
	var br := ArtKit.new()
	var gl := ArtKit.new()
	var liq := ArtKit.new()
	var mt := ArtKit.new()
	var tb := ArtKit.new()

	# --- Ring Stand #1 (distillation boiling flask + Bunsen burner) ---
	var s1 := Vector3(-0.58, y_top, -0.04)
	iron.box(s1 + Vector3(0, 0.012, 0), Vector3(0.16, 0.024, 0.22), Color("#34383E"))
	iron.cyl(s1 + Vector3(-0.055, 0.024, -0.07), 0.006, 0.50, Color("#7A8088"), 8)
	# wire gauze platform ring
	iron.tube(s1 + Vector3(-0.055, 0.16, -0.07), s1 + Vector3(0, 0.16, 0), 0.005, Color("#565C64"), 6)
	iron.box(s1 + Vector3(0, 0.16, 0), Vector3(0.13, 0.006, 0.13), Color("#6A7078"))
	# upper flask neck clamp
	iron.tube(s1 + Vector3(-0.055, 0.31, -0.07), s1 + Vector3(0, 0.31, 0), 0.006, Color("#4D535B"), 6)
	iron.cyl(s1 + Vector3(0, 0.30, 0), 0.022, 0.020, Color("#3E444C"), 10)

	# Brass Bunsen burner on Ring Stand #1 base
	br.cyl(s1 + Vector3(0, 0.024, 0), 0.036, 0.014, Color("#B88C38"), 12, 0.028)
	br.cyl(s1 + Vector3(0, 0.038, 0), 0.012, 0.088, Color("#C69A42"), 10)
	br.cyl(s1 + Vector3(0, 0.052, 0), 0.015, 0.018, Color("#9C7428"), 10)
	mt.tube(s1 + Vector3(0, 0.045, 0.014), s1 + Vector3(-0.09, 0.012, 0.14), 0.006, Color("#8E4234"), 6)

	# Round-bottom boiling flask on wire gauze + cork + thermometer
	var fl_c := s1 + Vector3(0, 0.225, 0)
	gl.blob(fl_c, Vector3(0.058, 0.058, 0.058), Color(0.90, 0.97, 1.0), 12, 7)
	gl.cyl(fl_c + Vector3(0, 0.050, 0), 0.016, 0.085, Color(0.90, 0.97, 1.0), 10)
	mt.cyl(fl_c + Vector3(0, 0.125, 0), 0.018, 0.024, Color("#8E5734"), 10, 0.021)
	gl.cyl(fl_c + Vector3(0, 0.145, 0), 0.0035, 0.16, Color(0.96, 0.99, 1.0), 6)
	mt.cyl(fl_c + Vector3(0, 0.148, 0), 0.0018, 0.095, Color("#D63028"), 6)

	# Animated boiling liquid inside the round-bottom flask
	var brew_liq_mat := emit_mat(Color("#48C4E0"), 0.25, 0.72)
	var brew_liq := MeshInstance3D.new()
	var bsm := SphereMesh.new()
	bsm.radius = 0.049
	bsm.height = 0.068
	brew_liq.mesh = bsm
	brew_liq.material_override = brew_liq_mat
	brew_liq.position = fl_c + Vector3(0, -0.012, 0)
	brew_liq.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	rig.add_child(brew_liq)

	# Animated blue Bunsen flame
	var flame := Node3D.new()
	flame.name = "BunsenFlame"
	flame.position = s1 + Vector3(0, 0.128, 0)
	rig.add_child(flame)
	var f_outer := _cyl(flame, 0.011, 0.042, Vector3(0, 0.021, 0), emit_mat(Color("#2D7BFF"), 2.4, 0.72), 0.001)
	f_outer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var f_inner := _cyl(flame, 0.006, 0.024, Vector3(0, 0.012, 0), emit_mat(Color("#9AEBFF"), 3.2, 0.85), 0.001)
	f_inner.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Animated rising bubbles inside the flask
	var bubbles: Array = []
	var b_mat := emit_mat(Color("#BFF6FF"), 1.2, 0.75)
	for bi in 4:
		var bb := MeshInstance3D.new()
		var bm := SphereMesh.new()
		bm.radius = 0.006 + float(bi) * 0.0015
		bm.height = bm.radius * 2.0
		bb.mesh = bm
		bb.material_override = b_mat
		bb.position = fl_c + Vector3((float(bi) - 1.5) * 0.012, -0.02, (float(bi % 2) - 0.5) * 0.014)
		bb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		rig.add_child(bb)
		bubbles.append(bb)

	# --- Ring Stand #2 + angled Liebig glass condenser + receiving Erlenmeyer ---
	var s2 := Vector3(-0.37, y_top, -0.06)
	iron.box(s2 + Vector3(0, 0.012, 0), Vector3(0.14, 0.024, 0.20), Color("#34383E"))
	iron.cyl(s2 + Vector3(-0.04, 0.024, -0.06), 0.006, 0.46, Color("#7A8088"), 8)
	var cond_a := fl_c + Vector3(0.015, 0.095, 0.0)
	var cond_b := Vector3(-0.24, y_top + 0.19, 0.03)
	iron.tube(s2 + Vector3(-0.04, 0.26, -0.06), (cond_a + cond_b) * 0.5, 0.006, Color("#525860"), 6)
	gl.tube(cond_a, cond_b, 0.008, Color(0.92, 0.98, 1.0), 8)
	gl.tube(cond_a.lerp(cond_b, 0.14), cond_a.lerp(cond_b, 0.86), 0.020, Color(0.86, 0.95, 1.0), 10)
	# condenser cooling hoses
	tb.tube(cond_a.lerp(cond_b, 0.22), Vector3(-0.48, y_top + 0.02, -0.20), 0.005, Color(0.88, 0.94, 0.98), 6)
	tb.tube(cond_a.lerp(cond_b, 0.78), Vector3(-0.30, y_top + 0.02, -0.20), 0.005, Color(0.88, 0.94, 0.98), 6)
	# receiving Erlenmeyer flask
	var er1 := Vector3(-0.23, y_top, 0.04)
	gl.cyl(er1, 0.042, 0.095, Color(0.90, 0.97, 1.0), 12, 0.014)
	gl.cyl(er1 + Vector3(0, 0.095, 0), 0.014, 0.035, Color(0.90, 0.97, 1.0), 10)
	liq.cyl(er1 + Vector3(0, 0.004, 0), 0.036, 0.032, Color(0.76, 0.92, 0.98), 10, 0.026)

	# --- Ring Stand #3 + tall Burette + Erlenmeyer on white stir plate ---
	var s3 := Vector3(-0.08, y_top, 0.02)
	iron.box(s3 + Vector3(0, 0.010, 0), Vector3(0.14, 0.020, 0.16), Color("#363B42"))
	iron.cyl(s3 + Vector3(-0.045, 0.020, -0.05), 0.006, 0.56, Color("#7A8088"), 8)
	mt.box(s3 + Vector3(0.01, 0.036, 0.01), Vector3(0.11, 0.032, 0.11), Color("#ECEAE4"))
	iron.tube(s3 + Vector3(-0.045, 0.36, -0.05), s3 + Vector3(0.01, 0.36, 0.01), 0.005, Color("#525860"), 6)
	# tall glass burette + blue stopcock
	gl.cyl(s3 + Vector3(0.01, 0.175, 0.01), 0.008, 0.38, Color(0.92, 0.98, 1.0), 10)
	mt.box(s3 + Vector3(0.01, 0.215, 0.01), Vector3(0.038, 0.012, 0.012), Color("#2459B2"))
	# Erlenmeyer on stir plate
	var er2 := s3 + Vector3(0.01, 0.052, 0.01)
	gl.cyl(er2, 0.038, 0.085, Color(0.90, 0.97, 1.0), 12, 0.013)
	gl.cyl(er2 + Vector3(0, 0.085, 0), 0.013, 0.028, Color(0.90, 0.97, 1.0), 10)
	liq.cyl(er2 + Vector3(0, 0.004, 0), 0.033, 0.028, Color(0.84, 0.94, 0.98), 10, 0.024)

	# --- Wooden Test Tube Rack with 7 glass test tubes & colored liquids ---
	var tr := Vector3(-0.10, y_top, -0.21)
	_box(rig, Vector3(0.24, 0.014, 0.064), tr + Vector3(0, 0.007, 0), wdark)
	_box(rig, Vector3(0.24, 0.014, 0.064), tr + Vector3(0, 0.095, 0), wdark)
	_box(rig, Vector3(0.016, 0.11, 0.060), tr + Vector3(-0.112, 0.055, 0), wdark)
	_box(rig, Vector3(0.016, 0.11, 0.060), tr + Vector3(0.112, 0.055, 0), wdark)
	var tube_cols := [
		Color(0.84, 0.92, 0.96), Color(0.82, 0.90, 0.94), Color(0.86, 0.94, 0.98),
		Color(0.20, 0.72, 0.88), Color(0.18, 0.56, 0.86), Color(0.82, 0.48, 0.12), Color(0.90, 0.62, 0.16)
	]
	var stopper_cols := [
		Color("#925735"), Color("#202226"), Color("#202226"), Color("#925735"),
		Color("#202226"), Color("#925735"), Color("#925735")
	]
	for ti in 7:
		var tx := tr.x - 0.09 + float(ti) * 0.030
		var tp := Vector3(tx, y_top + 0.014, tr.z)
		gl.cyl(tp, 0.0095, 0.135, Color(0.92, 0.98, 1.0), 8)
		liq.cyl(tp + Vector3(0, 0.004, 0), 0.0078, 0.048 + float(ti % 3) * 0.014, tube_cols[ti], 8)
		mt.cyl(tp + Vector3(0, 0.132, 0), 0.010, 0.018, stopper_cols[ti], 8, 0.0115)

	iron.commit(rig, metal)
	br.commit(rig, brass)
	mt.commit(rig, matte)
	gl.commit(rig, glass, false)
	liq.commit(rig, vc_liquid_mat(0.76), false)
	tb.commit(rig, tubing_mat, false)

	return {
		"chem_rig": rig,
		"flame": flame,
		"bubbles": bubbles,
		"brew_liq_mat": brew_liq_mat,
	}

# ---------- upgraded Book Scanner ----------
static func _build_scanner(bench: Node3D, metal: Material, brass: Material, matte: Material) -> Dictionary:
	var scanner := Node3D.new()
	scanner.name = "BookScanner"
	scanner.position = Vector3(0.30, 0.88, 0.03)
	scanner.scale = Vector3.ONE * 0.76
	bench.add_child(scanner)

	var frame_c := Color("#C8CED6")
	var dark_c := Color("#202329")
	var alum := ArtKit.new()
	var body := ArtKit.new()
	var br := ArtKit.new()

	# Base plate + rubber feet + 2020 aluminum extrusion perimeter frame + corner gussets
	body.box(Vector3(0, 0.018, 0), Vector3(0.80, 0.024, 0.50), dark_c)
	for fx in [-0.36, 0.36]:
		for fz in [-0.21, 0.21]:
			body.cyl(Vector3(fx, 0, fz), 0.022, 0.008, Color("#14161A"), 8)
	# aluminum extrusion rails
	alum.box(Vector3(0, 0.038, -0.22), Vector3(0.78, 0.024, 0.024), frame_c)
	alum.box(Vector3(0, 0.038, 0.22), Vector3(0.78, 0.024, 0.024), frame_c)
	alum.box(Vector3(-0.37, 0.038, 0), Vector3(0.024, 0.024, 0.44), frame_c)
	alum.box(Vector3(0.37, 0.038, 0), Vector3(0.024, 0.024, 0.44), frame_c)
	# vertical camera mast + horizontal gantry arm + corner gusset
	alum.box(Vector3(-0.36, 0.32, -0.20), Vector3(0.028, 0.60, 0.028), frame_c)
	alum.box(Vector3(-0.17, 0.61, -0.20), Vector3(0.42, 0.026, 0.026), frame_c)
	alum.box(Vector3(-0.33, 0.58, -0.20), Vector3(0.055, 0.055, 0.016), Color("#9AA2AC"))
	# pivot axle for V-cradle
	alum.tube(Vector3(0, 0.20, -0.22), Vector3(0, 0.20, 0.22), 0.012, Color("#A4ACB6"), 10)
	alum.box(Vector3(0, 0.12, -0.22), Vector3(0.036, 0.17, 0.020), frame_c)
	alum.box(Vector3(0, 0.12, 0.22), Vector3(0.036, 0.17, 0.020), frame_c)

	# Microcontroller PCB + IC chip + pin headers + glowing status LED
	body.box(Vector3(0.29, 0.036, 0.18), Vector3(0.13, 0.012, 0.085), Color("#186438"))
	body.box(Vector3(0.29, 0.045, 0.18), Vector3(0.042, 0.008, 0.042), Color("#1A1C20"))
	br.box(Vector3(0.24, 0.045, 0.155), Vector3(0.014, 0.012, 0.045), Color("#D2A848"))
	var mcu_led := _box(scanner, Vector3(0.012, 0.008, 0.012), Vector3(0.34, 0.046, 0.20), emit_mat(Color("#28FF72"), 2.2))
	mcu_led.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Dual blue micro-servos with white servo horns
	for sz in [-0.21, -0.14]:
		body.box(Vector3(0.30, 0.29, sz), Vector3(0.048, 0.042, 0.026), Color("#2256A8"))
		body.box(Vector3(0.30, 0.315, sz), Vector3(0.062, 0.008, 0.012), Color("#EAEFF5"))
	# Air-jet blower fan housing + brass nozzle
	body.box(Vector3(0.33, 0.10, 0.10), Vector3(0.11, 0.095, 0.11), Color("#2C3038"))
	alum.cyl(Vector3(0.33, 0.148, 0.10), 0.042, 0.012, Color("#404650"), 14)
	br.tube(Vector3(0.29, 0.135, 0.09), Vector3(0.21, 0.155, 0.07), 0.011, Color("#C69A42"), 8)

	# USB Camera module on mast + lens barrel + glass lens + red tally LED
	body.box(Vector3(0.0, 0.58, -0.16), Vector3(0.085, 0.052, 0.068), dark_c)
	alum.cyl(Vector3(0.0, 0.538, -0.16), 0.022, 0.024, Color("#6A727C"), 12)
	var cam_lens := _cyl(scanner, 0.016, 0.006, Vector3(0.0, 0.536, -0.16), metal_mat(Color("#204878"), 0.4, 0.08))
	cam_lens.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var cam_led := _box(scanner, Vector3(0.010, 0.010, 0.006), Vector3(0.032, 0.59, -0.125), emit_mat(Color("#FF3838"), 2.4))
	cam_led.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Cables routing from camera down mast & from servos/blower to MCU
	var cab := Color("#1B1E24")
	body.tube(Vector3(-0.04, 0.58, -0.17), Vector3(-0.34, 0.58, -0.20), 0.006, cab, 6)
	body.tube(Vector3(-0.34, 0.58, -0.20), Vector3(-0.34, 0.05, -0.20), 0.006, cab, 6)
	body.tube(Vector3(-0.34, 0.05, -0.20), Vector3(0.24, 0.04, 0.16), 0.006, cab, 6)
	body.tube(Vector3(0.30, 0.27, -0.20), Vector3(0.34, 0.12, -0.05), 0.005, Color("#2452A0"), 6)
	body.tube(Vector3(0.34, 0.12, -0.05), Vector3(0.30, 0.04, 0.14), 0.005, Color("#2452A0"), 6)
	body.tube(Vector3(0.33, 0.07, 0.14), Vector3(0.31, 0.04, 0.17), 0.005, Color("#B83228"), 6)

	alum.commit(scanner, metal)
	body.commit(scanner, matte)
	br.commit(scanner, brass)

	# Spinning 6-blade blower fan
	var fan_blades := Node3D.new()
	fan_blades.name = "FanBlades"
	fan_blades.position = Vector3(0.33, 0.156, 0.10)
	scanner.add_child(fan_blades)
	var fk := ArtKit.new()
	fk.cyl(Vector3(0, -0.005, 0), 0.011, 0.012, Color("#606874"), 8)
	for bi in 6:
		var ang := TAU * float(bi) / 6.0
		var bas := Basis(Vector3.UP, ang) * Basis(Vector3.RIGHT, 0.35)
		fk.box_basis(Vector3(cos(ang) * 0.024, 0, sin(ang) * 0.024), Vector3(0.028, 0.004, 0.012), Color("#8B95A2"), bas)
	fk.commit(fan_blades, metal, false)

	# Self-leveling counterweighted V-cradle + detailed open book
	var cradle := Node3D.new()
	cradle.name = "Cradle"
	cradle.position = Vector3(0, 0.20, 0)
	scanner.add_child(cradle)
	var ck := ArtKit.new()
	var cw := ArtKit.new()
	for s in [-1.0, 1.0]:
		var tilt := Basis(Vector3.FORWARD, -s * deg_to_rad(28.0))
		ck.box_basis(Vector3(s * 0.125, 0.042, 0), Vector3(0.30, 0.014, 0.40), Color("#383430"), tilt)
		# cloth hardcovers + cream page stacks
		ck.box_basis(Vector3(s * 0.12, 0.056, 0), Vector3(0.26, 0.008, 0.36), Color("#253654"), tilt)
		ck.box_basis(Vector3(s * 0.115, 0.075, 0), Vector3(0.24, 0.028, 0.34), Color("#F4F0E2"), tilt)
	cw.box(Vector3(0, -0.095, 0), Vector3(0.026, 0.13, 0.026), Color("#8A929C"))
	cw.cyl(Vector3(0, -0.17, 0), 0.046, 0.036, Color("#C49A42"), 12)
	ck.commit(cradle, matte)
	cw.commit(cradle, brass)

	# Printed page top quads on left & right stacks + hinged turning page
	var pmat := _tex_mat(_page_tex("scanner_book_page", true), 0.85)
	for s in [-1.0, 1.0]:
		var pq := _box(cradle, Vector3(0.23, 0.002, 0.33), Vector3(s * 0.115, 0.091, 0), pmat, Vector3(0, 0, -s * deg_to_rad(28.0)))
		pq.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	var page := Node3D.new()
	page.name = "Page"
	page.position = Vector3(0, 0.105, 0)
	cradle.add_child(page)
	var pm := _box(page, Vector3(0.23, 0.003, 0.33), Vector3(0.115, 0, 0), pmat, Vector3(0, 0, -deg_to_rad(28.0)))
	pm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Wiper arm + silicone friction wheel
	var arm := Node3D.new()
	arm.name = "Arm"
	arm.position = Vector3(0.30, 0.30, -0.20)
	scanner.add_child(arm)
	var ak := ArtKit.new()
	ak.box(Vector3(0, 0, 0.145), Vector3(0.020, 0.020, 0.29), frame_c)
	ak.box(Vector3(-0.015, -0.015, 0.28), Vector3(0.034, 0.032, 0.026), Color("#808892"))
	ak.commit(arm, metal)
	var wheel := _cyl(arm, 0.036, 0.048, Vector3(-0.02, -0.03, 0.28), metal_mat(Color("#E86A74"), 0.05, 0.48), -1.0, Vector3(0, 0, PI / 2))

	# Air-jet blower puffs
	var blower_puffs: Array = []
	var pf_mat := emit_mat(Color(0.76, 0.94, 1.0), 0.7, 0.55)
	for i in 3:
		var pf := _cyl(scanner, 0.012 + float(i) * 0.006, 0.008, Vector3(0.19 - float(i) * 0.032, 0.155, 0.065), pf_mat, -1.0, Vector3(0, 0, PI / 2))
		pf.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		blower_puffs.append(pf)

	# Glowing LED strips in aluminum diffuser channels
	var led_mat := emit_mat(Color(1.0, 0.96, 0.84), 1.15)
	for z in [-0.1, 0.1]:
		_box(scanner, Vector3(0.36, 0.016, 0.028), Vector3(-0.02, 0.612, -0.20 + z * 1.6), metal)
		var led := _box(scanner, Vector3(0.34, 0.009, 0.018), Vector3(-0.02, 0.600, -0.20 + z * 1.6), led_mat)
		led.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var scan_light := SpotLight3D.new()
	scan_light.position = Vector3(0, 0.58, -0.05)
	scan_light.rotation_degrees = Vector3(-90, 0, 0)
	scan_light.light_color = Color(1.0, 0.96, 0.85)
	scan_light.light_energy = 0.50
	scan_light.spot_range = 0.9
	scan_light.spot_angle = 48.0
	scan_light.shadow_enabled = false
	scanner.add_child(scan_light)

	scanner.visible = false
	return {
		"scanner": scanner,
		"cradle": cradle,
		"page": page,
		"arm": arm,
		"wheel": wheel,
		"fan_blades": fan_blades,
		"blower_puffs": blower_puffs,
		"led_mat": led_mat,
	}
