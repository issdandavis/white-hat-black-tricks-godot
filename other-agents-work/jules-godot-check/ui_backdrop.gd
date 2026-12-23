extends SceneTree
# Lampwell Threshold preview (Forward+). MODE=court (assembled 80 m court) | kit (one shot per piece) | lod (LOD0 vs LOD1)
const D := "res://dive/lampwell/"
var shots: Array = []; var si := -1; var wait := 0; var cam: Camera3D; var rt: Node3D; var mode := "court"
var water_mat: ShaderMaterial
func hx(h: String) -> Color: return Color.html(h)
func inst(piece: String, pos: Vector3, rot_deg := 0.0, sc := Vector3.ONE, lod_end := 32.0) -> Node3D:
	var n: Node3D = (load(D + piece + ".glb") as PackedScene).instantiate(); rt.add_child(n)
	n.position = pos; n.rotation_degrees.y = rot_deg; n.scale = sc
	for c in _all(n, "MeshInstance3D"):
		var mi := c as MeshInstance3D
		if String(mi.name).contains("_water_"): mi.material_override = water_mat
		if String(mi.name).ends_with("LOD0"):
			mi.visibility_range_end = lod_end; mi.visibility_range_end_margin = 4.0; mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		elif String(mi.name).ends_with("LOD1"):
			mi.visibility_range_begin = lod_end; mi.visibility_range_begin_margin = 4.0; mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		if mode == "lod" or mode == "kit":
			mi.visibility_range_begin = 0; mi.visibility_range_end = 0
	return n
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func env_setup() -> void:
	var sun := DirectionalLight3D.new(); rt.add_child(sun)
	sun.light_color = hx("#F0E2B0"); sun.light_energy = 1.15; sun.light_angular_distance = 0.35; sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 90.0; sun.shadow_bias = 0.03
	# azimuth 210 deg, elevation 28 deg (fixed; this sun does not follow the town clock)
	sun.rotation_degrees = Vector3(-28, 210, 0)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH)
	var env := Environment.new(); var we := WorldEnvironment.new(); we.environment = env; rt.add_child(we)
	var sky := Sky.new(); var sm := ShaderMaterial.new(); sm.shader = load(D + "shaders/lampwell_sky.gdshader"); sky.sky_material = sm
	env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = hx("#5E7A7C"); env.ambient_light_energy = 0.35
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 0.85
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_light_color = hx("#1A3C40")
	env.fog_depth_begin = 18.0; env.fog_depth_end = 70.0; env.fog_density = 0.55; env.fog_sky_affect = 0.0; env.fog_sun_scatter = 0.15
	env.ssao_enabled = true; env.ssao_radius = 1.2; env.ssao_intensity = 1.6
	env.glow_enabled = true; env.glow_intensity = 0.6; env.glow_hdr_threshold = 1.2
	env.adjustment_enabled = true; env.adjustment_saturation = 0.95
	water_mat = ShaderMaterial.new(); water_mat.shader = load(D + "shaders/lampwell_water.gdshader")
func lamp_light(p: Vector3) -> void:
	var l := OmniLight3D.new(); rt.add_child(l); l.position = p + Vector3(0, 1.75, 0)
	l.light_color = hx("#F0E2B0"); l.light_energy = 1.6; l.omni_range = 7.0; l.omni_attenuation = 1.4
func court() -> void:
	inst("lw_lampwell_16m", Vector3.ZERO, 0, Vector3.ONE, 70.0)
	for i in range(-10, 10):
		for k in range(-10, 10):
			var x := 4.0 * i + 2.0; var z := 4.0 * k + 2.0
			if absf(x) < 12 and absf(z) < 12: continue
			if absf(z - 2.0) < 0.1 and absf(x) > 12 and absf(x) < 32: continue   # the dry channel row
			inst("lw_paving_4x4", Vector3(x, 0, z), 90.0 * ((i * 7 + k * 3) % 4))
	for i in range(-8, 8):
		var x := 4.0 * i + 2.0
		if absf(x) > 12 and absf(x) < 32: inst("lw_channel_4m", Vector3(x, 0, 2.0), 90.0)
	for side in 4:
		var rot := 90.0 * side
		var b := Basis(Vector3.UP, deg_to_rad(rot))
		# 8 columns per side at x = -28..28 (bays centred on the axes, so the entry axis is open), corners open
		for t in range(-4, 4):
			var cx := 8.0 * t + 4.0
			inst("lw_column_8_5m", b * Vector3(cx, 0, -34.0), rot, Vector3.ONE, 40.0)
			if t < 3: inst("lw_beam_8m", b * Vector3(cx + 4.0, 0, -34.0), rot, Vector3.ONE, 40.0)
			if t < 3 and (t + side) % 2 == 0: inst("lw_banner", b * Vector3(cx + 4.0, 9.0, -33.35), rot)
			if t < 3: var lp := b * Vector3(cx + 4.0, 0, -31.0); inst("lw_lamp_bowl", lp, rot); lamp_light(lp)
		for t in range(-10, 10):
			var x := 4.0 * t + 2.0
			if side == 2:
				inst("lw_court_edge_4m", b * Vector3(x, 0, -40.0), rot)
				continue
			if side == 0 and absf(x) < 4: continue
			inst("lw_wall_4m", b * Vector3(x, 0, -40.4), rot)
		if side == 0:
			inst("lw_threshold_arch", Vector3(0, 0, -40.4), 0)
			for sx in [-1, 1]: inst("lw_wall_4m", Vector3(sx * 3.3, 0, -40.4), 0, Vector3(0.35, 1, 1))
	# Jules for scale (1.80 m)
	if ResourceLoader.exists("res://jules.glb"):
		var j: Node3D = (load("res://jules.glb") as PackedScene).instantiate(); rt.add_child(j); j.position = Vector3(1.5, 0, -9.0) if OS.get_environment("UI") == "" else Vector3(0.6, 0, -33.0); j.rotation_degrees.y = 200 if OS.get_environment("UI") == "" else 180
		var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]; ap.play("jules_idle" if OS.get_environment("UI") != "" else "jules_idle_relaxed")
	if OS.get_environment("UI") != "":
		shots = [["ui_phone_arch", Vector3(-0.2, 2.3, -29.0), Vector3(0.9, 1.75, -37.0), 50.0],
			["ui_dive_court_wide", Vector3(-9.0, 2.0, -26.0), Vector3(3.0, 1.9, -36.0), 58.0]]
		return
	shots = [["court_hero_from_arch", Vector3(0, 1.7, -37.5), Vector3(0, 1.6, 0), 58.0],
		["court_high_wide", Vector3(30, 14, 30), Vector3(-2, 0, -4), 58.0],
		["court_lampwell_close", Vector3(4.5, 1.65, -11.5), Vector3(-1.0, 0.2, -3.0), 58.0],
		["court_colonnade_walk", Vector3(37.2, 1.7, -22), Vector3(36.0, 3.2, 14), 58.0],
		["court_edge_into_fog", Vector3(-6, 1.7, 30), Vector3(4, 0.0, 50), 58.0],
		["court_thirdperson_3_8m", Vector3(1.5 + 3.5 * sin(deg_to_rad(20)), 1.45 + 1.3, -9.0 - 3.5 * cos(deg_to_rad(20)) * -1.0), Vector3(1.5, 1.45, -9.0), 58.0]]
func kit() -> void:
	var pieces := [["lw_paving_4x4", 7.0, 1.5], ["lw_wall_4m", 8.0, 2.0], ["lw_column_8_5m", 13.0, 4.2], ["lw_beam_8m", 13.0, 9.0], ["lw_lamp_bowl", 4.0, 1.0],
		["lw_threshold_arch", 11.0, 3.4], ["lw_lampwell_16m", 26.0, 0.0], ["lw_court_edge_4m", 7.0, 0.5], ["lw_channel_4m", 7.0, -0.2], ["lw_banner", 7.0, 0.0]]
	var only := OS.get_environment("ONLY")
	var x := 0.0
	for p in pieces:
		if only != "" and p[0] != only: continue
		var pos := Vector3(x, 0, 0); var off := Vector3(0, 0, 0)
		if p[0] == "lw_banner": pos.y = 9.0
		inst(p[0], pos)
		if p[0] == "lw_lamp_bowl": lamp_light(pos)
		var d: float = p[1]
		shots.append([p[0], pos + Vector3(d * 0.55, maxf(1.6, p[2] + d * 0.25), d * 0.85), pos + Vector3(0, p[2], 0), 45.0])
		x += 60.0
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(800, 200); g.mesh = pm; rt.add_child(g); g.position = Vector3(270, -0.65, 0)
	var gm := StandardMaterial3D.new(); gm.albedo_color = hx("#3A4446"); g.material_override = gm
func lod() -> void:
	var pieces := [["lw_column_8_5m", 13.0, 4.2], ["lw_threshold_arch", 11.0, 3.4], ["lw_lampwell_16m", 26.0, 0.0], ["lw_lamp_bowl", 4.0, 1.0]]
	var x := 0.0
	for p in pieces:
		for li in 2:
			var n := inst(p[0], Vector3(x + li * (p[1] * 0.75), 0, 0))
			for c in _all(n, "MeshInstance3D"):
				var nm := String((c as Node).name)
				if nm.ends_with("LOD%d" % (1 - li)): (c as Node3D).visible = false
			if p[0] == "lw_lamp_bowl": lamp_light(Vector3(x + li * (p[1] * 0.75), 0, 0))
		var d: float = p[1]
		shots.append([p[0] + "_lod0_vs_lod1", Vector3(x + d * 0.375, maxf(1.6, p[2] + d * 0.2), d * 1.45), Vector3(x + d * 0.375, p[2], 0), 45.0])
		x += 80.0
func _initialize() -> void:
	mode = OS.get_environment("MODE") if OS.get_environment("MODE") != "" else "court"
	rt = Node3D.new(); get_root().add_child(rt); env_setup()
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true; cam.far = 400.0
	if mode == "court": court()
	elif mode == "kit": kit()
	else: lod()
	print("NODES ", _all(rt, "MeshInstance3D").size())
func _process(_d: float) -> bool:
	if wait > 0:
		wait -= 1
		if wait == 0:
			get_root().get_texture().get_image().save_png("res://dive_shots/lw_%s.png" % shots[si][0]); print("SHOT ", shots[si][0])
		return false
	si += 1
	if si >= shots.size(): print("LW DONE"); return true
	var s = shots[si]; cam.fov = s[3]; cam.look_at_from_position(s[1], s[2]); wait = 8
	return false
