class_name PcDeskUpgrade
extends RefCounted
## High-fidelity procedural PC desk upgrade for Jules's bedroom.
## Curved ultrawide monitor with CampusOS code texture, monitor light bar, RGB mechanical keyboard
## with per-key emissive color variation, gaming mouse with glowing logo, game controller,
## dark desk mat, wood desk (CC0 PBR via PbrLib), and teal LED back strip.
## Keeps exact desk footprint (2.0 x 0.9, top at y0 + 0.84) so unpacking and inspect props sit flush.

static var _screen_tex: ImageTexture
static var _rgb_shader: Shader

static func _get_rgb_mat() -> ShaderMaterial:
	if _rgb_shader == null:
		_rgb_shader = Shader.new()
		_rgb_shader.code = """
shader_type spatial;
void fragment() {
	ALBEDO = COLOR.rgb * 0.45;
	EMISSION = COLOR.rgb * 1.65;
	ROUGHNESS = 0.35;
}
"""
	var sm := ShaderMaterial.new()
	sm.shader = _rgb_shader
	return sm

static func _campus_os_tex() -> ImageTexture:
	if _screen_tex:
		return _screen_tex
	var w := 512
	var h := 192
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	# deep midnight teal IDE backdrop
	img.fill(Color("#07131B"))
	# top window chrome bar + bottom status bar
	for x in w:
		for y in range(0, 12):
			img.set_pixel(x, y, Color("#0D2230"))
		for y in range(h - 10, h):
			img.set_pixel(x, y, Color("#0A3042"))
	# file tree sidebar (left 82px)
	for x in range(0, 82):
		for y in range(12, h - 10):
			img.set_pixel(x, y, Color("#091924"))
	for y in range(12, h - 10):
		img.set_pixel(82, y, Color("#153A4E"))
		img.set_pixel(372, y, Color("#153A4E"))
	# file tree items
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261217
	for row in range(20, h - 18, 9):
		var indent := 8 + (row % 3) * 6
		var ln := rng.randi_range(24, 52)
		var col := Color("#39A8B8") if row % 18 == 0 else Color("#6E8FA0")
		for x in range(indent, mini(indent + ln, 76)):
			img.set_pixel(x, row, col)
			img.set_pixel(x, row + 1, col)
	# main code pane (x = 92 .. 364, y = 18 .. 124) with syntax-highlighted lines
	var syn := [Color("#5CE1E6"), Color("#FFD166"), Color("#80ED99"), Color("#C792EA"), Color("#FF7B72"), Color("#D8E6F0")]
	for row in range(20, 122, 7):
		var indent := 96 + (rng.randi_range(0, 3)) * 12
		var x := indent
		var segs := rng.randi_range(2, 5)
		for si in segs:
			var wl := rng.randi_range(12, 42)
			var sc: Color = syn[rng.randi_range(0, syn.size() - 1)]
			for gx in range(x, mini(x + wl, 360)):
				img.set_pixel(gx, row, sc)
				img.set_pixel(gx, row + 1, sc)
			x += wl + 5
			if x >= 354:
				break
	# terminal pane at bottom center (y = 128 .. 178)
	for x in range(83, 372):
		img.set_pixel(x, 126, Color("#1A4A60"))
	for row in range(134, 174, 8):
		var col := Color("#42F5A7") if row == 134 else Color("#8AC6D1")
		var end_x := rng.randi_range(160, 345)
		for x in range(94, end_x):
			if (x / 7) % 4 != 3:
				img.set_pixel(x, row, col)
				img.set_pixel(x, row + 1, col)
	# right-side HUD widgets (two glowing mini-viewports / telemetry cards)
	for card_y: int in [20, 102]:
		for x in range(384, 500):
			for y in range(card_y, card_y + 68):
				if x <= 385 or x >= 498 or y <= card_y + 1 or y >= card_y + 66:
					img.set_pixel(x, y, Color("#24D8C8"))
				else:
					img.set_pixel(x, y, Color("#0C202C"))
		# glowing amber/cyan horizon / graph inside card
		for t in 100:
			var px := 392 + t
			var py := card_y + 38 + int(sin(float(t) * 0.14 + float(card_y)) * 14.0)
			for dy in [-1, 0, 1]:
				img.set_pixel(px, clampi(py + dy, card_y + 3, card_y + 64), Color("#FFB84D") if card_y == 20 else Color("#3AE8D8"))
	_screen_tex = ImageTexture.create_from_image(img)
	return _screen_tex

static func _curved_panel_mesh(width: float, height: float, radius: float, segs := 14) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var arc := width / radius
	for i in segs:
		var u0 := float(i) / float(segs)
		var u1 := float(i + 1) / float(segs)
		var a0 := (u0 - 0.5) * arc
		var a1 := (u1 - 0.5) * arc
		var x0 := sin(a0) * radius
		var z0 := radius - cos(a0) * radius
		var x1 := sin(a1) * radius
		var z1 := radius - cos(a1) * radius
		var n0 := Vector3(-sin(a0), 0, cos(a0)).normalized()
		var n1 := Vector3(-sin(a1), 0, cos(a1)).normalized()
		var y0 := -height * 0.5
		var y1 := height * 0.5
		var bl := Vector3(x0, y0, z0)
		var br := Vector3(x1, y0, z1)
		var tr := Vector3(x1, y1, z1)
		var tl := Vector3(x0, y1, z0)
		st.set_normal(n0); st.set_uv(Vector2(u0, 1.0)); st.add_vertex(bl)
		st.set_normal(n1); st.set_uv(Vector2(u1, 0.0)); st.add_vertex(tr)
		st.set_normal(n1); st.set_uv(Vector2(u1, 1.0)); st.add_vertex(br)
		st.set_normal(n0); st.set_uv(Vector2(u0, 1.0)); st.add_vertex(bl)
		st.set_normal(n0); st.set_uv(Vector2(u0, 0.0)); st.add_vertex(tl)
		st.set_normal(n1); st.set_uv(Vector2(u1, 0.0)); st.add_vertex(tr)
	return st.commit()

## Build the upgraded PC desk at (-4.6, y0, -13.2) and return the curved screen MeshInstance3D.
static func build(w: WorldBuilder, parent: Node3D, y0: float) -> MeshInstance3D:
	var root := Node3D.new()
	root.name = "PcDeskHiFi"
	root.position = Vector3(-4.6, y0, -13.2)
	parent.add_child(root)

	# Keep the collision box for the desk top
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = Vector3(2.0, 0.84, 0.9)
	cs.shape = sh
	cs.position = Vector3(0, 0.42, 0)
	sb.add_child(cs)
	root.add_child(sb)

	# Wood desk top (2.0 x 0.06 x 0.9, top flush at y = 0.84) + steel trestle legs
	var desk_wood := BenchMeshes.wood_mat(Color("#8B603C"), 1.35)
	var steel := BenchMeshes.vc_metal(0.75, 0.36)
	var matte := BenchMeshes.vc_matte(0.80)
	BenchMeshes._box(root, Vector3(2.0, 0.06, 0.90), Vector3(0, 0.81, 0), desk_wood)
	var sk := ArtKit.new()
	for dx in [-0.90, 0.90]:
		sk.box(Vector3(dx, 0.39, -0.34), Vector3(0.05, 0.78, 0.05), Color("#20242A"))
		sk.box(Vector3(dx, 0.39, 0.34), Vector3(0.05, 0.78, 0.05), Color("#20242A"))
		sk.box(Vector3(dx, 0.04, 0), Vector3(0.05, 0.04, 0.76), Color("#20242A"))
		sk.box(Vector3(dx, 0.76, 0), Vector3(0.05, 0.04, 0.76), Color("#20242A"))
	sk.box(Vector3(0, 0.75, -0.34), Vector3(1.80, 0.045, 0.035), Color("#1A1D22"))
	sk.commit(root, steel)

	# Dark desk mat (1.16 x 0.005 x 0.42, leaves inspect_view props at x=-0.7 / +0.6 clean)
	BenchMeshes._box(root, Vector3(1.16, 0.005, 0.42), Vector3(0.02, 0.8425, 0.14), BenchMeshes.metal_mat(Color("#15181E"), 0.05, 0.92))

	# Curved Ultrawide Monitor (1.18 m wide x 0.42 m tall, radius 1.45 m)
	var mon_y := 1.18
	var mon_z := -0.24
	var bezel_mat := BenchMeshes.metal_mat(Color("#14171D"), 0.35, 0.40)
	var back_shell := MeshInstance3D.new()
	back_shell.mesh = _curved_panel_mesh(1.22, 0.45, 1.43, 14)
	back_shell.material_override = bezel_mat
	back_shell.position = Vector3(0, mon_y, mon_z - 0.016)
	root.add_child(back_shell)

	var screen := MeshInstance3D.new()
	screen.name = "CurvedUltrawideScreen"
	screen.mesh = _curved_panel_mesh(1.17, 0.405, 1.45, 14)
	var scr_mat := StandardMaterial3D.new()
	var stex := _campus_os_tex()
	scr_mat.albedo_texture = stex
	scr_mat.emission_enabled = true
	scr_mat.emission_texture = stex
	scr_mat.emission_energy_multiplier = 1.45
	scr_mat.roughness = 0.62
	screen.material_override = scr_mat
	screen.position = Vector3(0, mon_y, mon_z)
	root.add_child(screen)

	# Sculpted monitor V-stand
	var st_k := ArtKit.new()
	st_k.box(Vector3(0, 0.99, mon_z - 0.03), Vector3(0.08, 0.30, 0.035), Color("#23272F"))
	st_k.box_yaw(Vector3(-0.14, 0.852, mon_z + 0.04), Vector3(0.32, 0.014, 0.042), Color("#282D36"), 0.34)
	st_k.box_yaw(Vector3(0.14, 0.852, mon_z + 0.04), Vector3(0.32, 0.014, 0.042), Color("#282D36"), -0.34)
	st_k.commit(root, steel)

	# Monitor Light Bar on top center of ultrawide + soft downward OmniLight3D
	var lbar_pos := Vector3(0, mon_y + 0.235, mon_z + 0.035)
	BenchMeshes._cyl(root, 0.014, 0.46, lbar_pos, bezel_mat, -1.0, Vector3(0, 0, PI / 2))
	var lbar_emit := BenchMeshes._box(root, Vector3(0.42, 0.006, 0.012), lbar_pos + Vector3(0, -0.013, 0.002), BenchMeshes.emit_mat(Color("#FFF1D6"), 2.4))
	lbar_emit.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var lbar_light := OmniLight3D.new()
	lbar_light.position = lbar_pos + Vector3(0, -0.16, 0.28)
	lbar_light.light_color = Color("#FFEAD0")
	lbar_light.light_energy = 0.45
	lbar_light.omni_range = 1.4
	lbar_light.shadow_enabled = false
	root.add_child(lbar_light)

	# RGB Mechanical Keyboard (dark chassis + per-keycap rainbow emissive ArtKit mesh)
	var kb_pos := Vector3(-0.12, 0.854, 0.19)
	BenchMeshes._box(root, Vector3(0.42, 0.018, 0.145), kb_pos, bezel_mat, Vector3(0.06, 0, 0))
	var keys := ArtKit.new()
	var rows := 5
	var cols := 15
	for r in rows:
		for c in cols:
			if r == 4 and c >= 4 and c <= 9:
				if c == 4:
					var sp_col := Color.from_hsv(fmod(0.48 + 0.06, 1.0), 0.85, 1.0)
					keys.box(kb_pos + Vector3(-0.02, 0.013, 0.048), Vector3(0.145, 0.010, 0.018), sp_col)
				continue
			var kx := -0.182 + float(c) * 0.026
			var kz := -0.048 + float(r) * 0.024
			var hue := fmod(0.52 + float(c) * 0.055 + float(r) * 0.07, 1.0)
			var kcol := Color.from_hsv(hue, 0.82, 1.0)
			keys.box(kb_pos + Vector3(kx, 0.013 - float(r) * 0.001, kz), Vector3(0.020, 0.010, 0.018), kcol)
	keys.commit(root, _get_rgb_mat(), false)

	# Gaming Mouse with glowing cyan logo + braided cord
	var m_pos := Vector3(0.32, 0.856, 0.19)
	var mk := ArtKit.new()
	mk.blob(m_pos + Vector3(0, 0.008, 0), Vector3(0.036, 0.020, 0.060), Color("#1A1D24"), 10, 5)
	mk.cyl(m_pos + Vector3(0, 0.018, -0.028), 0.005, 0.016, Color("#303642"), 8)
	mk.tube(m_pos + Vector3(0, 0.002, -0.056), Vector3(0.28, 0.848, -0.08), 0.003, Color("#15181E"), 6)
	mk.commit(root, matte)
	var mlogo := BenchMeshes._box(root, Vector3(0.014, 0.004, 0.018), m_pos + Vector3(0, 0.027, 0.016), BenchMeshes.emit_mat(Color("#1AF2D6"), 2.6))
	mlogo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Game Controller resting on desk mat (right-back of keyboard)
	var ct_pos := Vector3(0.20, 0.858, 0.02)
	var ck := ArtKit.new()
	ck.xf = Transform3D(Basis(Vector3.UP, -0.28), ct_pos)
	ck.box(Vector3(0, 0.012, 0), Vector3(0.115, 0.024, 0.066), Color("#1E2128"))
	ck.box_yaw(Vector3(-0.056, 0.008, 0.024), Vector3(0.038, 0.024, 0.068), Color("#1A1D24"), 0.25)
	ck.box_yaw(Vector3(0.056, 0.008, 0.024), Vector3(0.038, 0.024, 0.068), Color("#1A1D24"), -0.25)
	# twin thumbsticks + D-pad + colored ABXY buttons
	ck.cyl(Vector3(-0.034, 0.022, -0.008), 0.011, 0.012, Color("#2C303A"), 8)
	ck.cyl(Vector3(0.022, 0.022, 0.012), 0.011, 0.012, Color("#2C303A"), 8)
	ck.box(Vector3(-0.024, 0.024, 0.014), Vector3(0.022, 0.005, 0.007), Color("#303642"))
	ck.box(Vector3(-0.024, 0.024, 0.014), Vector3(0.007, 0.005, 0.022), Color("#303642"))
	ck.cyl(Vector3(0.044, 0.024, -0.004), 0.005, 0.006, Color("#34D16A"), 6)
	ck.cyl(Vector3(0.054, 0.024, -0.012), 0.005, 0.006, Color("#E84A4A"), 6)
	ck.cyl(Vector3(0.034, 0.024, -0.012), 0.005, 0.006, Color("#3B8BF5"), 6)
	ck.cyl(Vector3(0.044, 0.024, -0.020), 0.005, 0.006, Color("#F2C94C"), 6)
	ck.commit(root, matte)
	var ct_led := BenchMeshes._cyl(root, 0.007, 0.004, ct_pos + Vector3(0, 0.026, -0.012), BenchMeshes.emit_mat(Color("#E6FFFF"), 2.4))
	ct_led.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Teal LED Strip along back of desk / wall + subtle teal OmniLight3D
	var led_strip := BenchMeshes._box(root, Vector3(1.88, 0.018, 0.014), Vector3(0, 0.855, -0.445), BenchMeshes.emit_mat(Color("#12F0D4"), 2.6))
	led_strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var teal_light := OmniLight3D.new()
	teal_light.position = Vector3(0, 1.05, -0.38)
	teal_light.light_color = Color("#18F0D6")
	teal_light.light_energy = 0.65
	teal_light.omni_range = 2.2
	teal_light.shadow_enabled = false
	root.add_child(teal_light)

	# Upgraded PC tower on the right end (world (-3.4, y0+1.14, -13.2) => local (1.2, 0.84, 0))
	BenchMeshes._box(root, Vector3(0.42, 0.54, 0.54), Vector3(1.20, 1.11, 0), bezel_mat)
	var pc_strip := BenchMeshes._box(root, Vector3(0.04, 0.46, 0.014), Vector3(1.20, 1.11, 0.275), BenchMeshes.emit_mat(Color("#18F0D6"), 2.2))
	pc_strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Desk chair (kept at exact world (-4.6, y0+0.5, -12.3) => local (0, 0.5, 0.9))
	w.box(parent, Vector3(0.5, 0.06, 0.5), Vector3(-4.6, y0 + 0.5, -12.3), Color(0.2, 0.2, 0.3))
	w.make_sign(parent, "CampusOS", Vector3(-4.6, y0 + 1.72, -13.42), w.NEON_CYAN, 26)

	return screen
