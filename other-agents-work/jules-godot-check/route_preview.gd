extends SceneTree
# Route-colour preview: a mock of the laundromat stair, a ledge and a door, "before" (game's current colours) vs "after" (route materials).
var MODE := "before"; var TIME := "day"; var frames := 0
func box(p: Node, size: Vector3, pos: Vector3, m: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = size; mi.mesh = bm; mi.material_override = m; mi.position = pos; mi.rotation_degrees = rot; p.add_child(mi); return mi
func sm(c: Color, e := 0.0, r := 0.7) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_color = c; m.roughness = r
	if e > 0.0: m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = e
	return m
func R(n: String) -> Material: return load("res://assets/materials/route/%s.tres" % n)
func lut() -> ImageTexture3D:
	var n := 17; var imgs: Array[Image] = []
	for zb in n:
		var img := Image.create(n, n, false, Image.FORMAT_RGB8)
		for yg in n:
			for xr in n:
				img.set_pixel(xr, yg, grade(Color(float(xr)/(n-1), float(yg)/(n-1), float(zb)/(n-1))))
		imgs.append(img)
	var t := ImageTexture3D.new(); t.create(Image.FORMAT_RGB8, n, n, n, false, imgs); return t
func grade(c: Color) -> Color:
	var l := c.get_luminance(); var sh := pow(1.0 - l, 2.2); var hi := pow(l, 2.0)
	var o := Color(c.r, c.g, c.b)
	o.r += -0.018 * sh + 0.035 * hi; o.g += 0.006 * sh + 0.018 * hi; o.b += 0.03 * sh - 0.02 * hi
	var mx := maxf(o.r, maxf(o.g, o.b)); var mn := minf(o.r, minf(o.g, o.b))
	var boost := 0.16 * (1.0 - (mx - mn)); var g := o.get_luminance()
	o = Color(g, g, g).lerp(o, 1.0 + boost)
	o.r = o.r + 0.02 * (1.0 - o.r) * sh; o.g = o.g + 0.02 * (1.0 - o.g) * sh
	return o

func _initialize() -> void:
	MODE = OS.get_environment("MODE"); TIME = OS.get_environment("TIME")
	var r := Node3D.new(); get_root().add_child(r)
	var FY := 3.5; var ang := rad_to_deg(atan2(FY, 8.0)); var hyp := sqrt(FY * FY + 64.0)
	box(r, Vector3(40, 0.2, 40), Vector3(0, -0.1, -8), sm(Color(0.22, 0.20, 0.30), 0, 0.9))
	box(r, Vector3(5, 7, 0.3), Vector3(3.0, 3.5, -14.5), sm(Color(0.38, 0.78, 0.86), 0, 0.9))   # building wall (teal laundromat)
	box(r, Vector3(12, 5, 0.3), Vector3(-6, 2.5, -10), sm(Color(0.38, 0.78, 0.86), 0, 0.9))
	var nosing_mat: Material = R("route_stair_nosing_gold")
	if MODE == "before":
		box(r, Vector3(2, 0.2, hyp), Vector3(7.2, FY / 2 - 0.1, -6), sm(Color(0.95, 0.75, 0.3)), Vector3(ang, 0, 0))
		box(r, Vector3(0.1, 1.0, hyp), Vector3(8.25, FY / 2 + 0.5, -6), sm(Color(1.0, 0.25, 0.75), 1.2), Vector3(ang, 0, 0))
		box(r, Vector3(2.2, 0.2, 4), Vector3(7.2, FY - 0.1, -12), sm(Color(0.95, 0.75, 0.3)))
		box(r, Vector3(0.1, 1.0, 4), Vector3(8.25, FY + 0.5, -12), sm(Color(1.0, 0.25, 0.75), 1.2))
		box(r, Vector3(1.1, 2.1, 0.05), Vector3(7.2, FY + 1.05, -13.95), sm(Color(0.95, 0.75, 0.3)))
		box(r, Vector3(2.2, 2.6, 0.15), Vector3(7.2, FY + 1.3, -14.05), sm(Color(0.35, 0.3, 0.6)))
		box(r, Vector3(3, 0.5, 0.5), Vector3(-2, 0.25, -4), sm(Color(0.8, 0.78, 0.86)))   # ledge
		box(r, Vector3(0.5, 0.55, 0.5), Vector3(-3.4, 0.27, -4), sm(Color(0.8, 0.78, 0.86)))
		box(r, Vector3(3.0, 0.9, 0.2), Vector3(-6, 2.6, -9.8), sm(Color(1.0, 0.25, 0.75), 1.0))   # SPINS-style sign
	else:
		box(r, Vector3(2, 0.2, hyp), Vector3(7.2, FY / 2 - 0.1, -6), R("laundromat_stair_slab_calm"), Vector3(ang, 0, 0))
		for i in 12:   # nosing strips on each tread edge
			var t := (i + 0.5) / 12.0
			box(r, Vector3(2.0, 0.012, 0.16), Vector3(7.2, FY * t + 0.012, -2 - 8.0 * t - 0.33), nosing_mat, Vector3(ang, 0, 0))
		box(r, Vector3(0.1, 1.0, hyp), Vector3(8.25, FY / 2 + 0.5, -6), R("route_rail_coral"), Vector3(ang, 0, 0))
		box(r, Vector3(2.2, 0.2, 4), Vector3(7.2, FY - 0.1, -12), R("laundromat_stair_slab_calm"))
		box(r, Vector3(0.1, 1.0, 4), Vector3(8.25, FY + 0.5, -12), R("route_rail_coral"))
		box(r, Vector3(2.2, 2.6, 0.15), Vector3(7.2, FY + 1.3, -14.05), R("route_door_frame_coral"))
		box(r, Vector3(1.1, 2.1, 0.05), Vector3(7.2, FY + 1.05, -13.95), R("route_door_gold"))
		box(r, Vector3(3, 0.5, 0.5), Vector3(-2, 0.25, -4), sm(Color(0.8, 0.78, 0.86)))
		box(r, Vector3(0.5, 0.55, 0.5), Vector3(-3.4, 0.27, -4), R("route_ledge_gold"))      # ledge END cap in gold
		box(r, Vector3(0.5, 0.55, 0.5), Vector3(-0.6, 0.27, -4), R("route_ledge_gold"))
		box(r, Vector3(3.0, 0.9, 0.2), Vector3(-6, 2.6, -9.8), R("sign_neon_soft"))
	var sun := DirectionalLight3D.new(); r.add_child(sun); sun.shadow_enabled = true
	var env := Environment.new(); var we := WorldEnvironment.new(); we.environment = env; r.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	if TIME == "night":
		sun.light_color = Color(0.62, 0.68, 1.0); sun.light_energy = 0.16; sun.rotation_degrees = Vector3(-40, 30, 0)
		env.background_color = Color(0.05, 0.06, 0.16); env.ambient_light_color = Color(0.30, 0.33, 0.52); env.ambient_light_energy = 0.78
	else:
		sun.light_color = Color(1.0, 0.97, 0.9); sun.light_energy = 1.6; sun.rotation_degrees = Vector3(-50, 40, 0)
		env.background_color = Color(0.55, 0.75, 0.98); env.ambient_light_color = Color(0.8, 0.87, 1.0); env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.05; env.tonemap_white = 6.0
	env.adjustment_enabled = true; env.adjustment_saturation = 1.12; env.adjustment_contrast = 1.1; env.adjustment_color_correction = lut()
	env.glow_enabled = true; env.glow_intensity = 0.5; env.glow_bloom = 0.12; env.ssao_enabled = true
	var cam := Camera3D.new(); r.add_child(cam); cam.current = true; cam.fov = 55
	cam.look_at_from_position(Vector3(-2.5, 3.0, 9.0), Vector3(2.5, 2.0, -8.0))
func _process(_d: float) -> bool:
	frames += 1
	if frames == 8:
		get_root().get_texture().get_image().save_png("res://props_shots/route_%s_%s.png" % [MODE, TIME]); return true
	return false
