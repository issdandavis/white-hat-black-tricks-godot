extends SceneTree
# Enemy preview (Forward+): per-enemy clip frames + a scale lineup next to Jules. Writes dive_shots/en_<enemy>__<clip>__<t>.png
const D := "res://dive/lampwell/"
const E := "res://dive/enemies/"
var shots: Array = []; var si := -1; var wait := 0; var cam: Camera3D; var rt: Node3D; var mode := "court"
var water_mat: ShaderMaterial
var en: Node3D; var ap: AnimationPlayer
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
		if false:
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

func fracs(clip: String, loop: bool) -> Array:
	if clip.ends_with("defeat"): return [0.3, 0.65, 0.99]
	if clip.contains("tell"): return [0.5, 0.99]
	if loop: return [0.25, 0.75]
	return [0.45]
func aabb_of(n: Node3D) -> AABB:
	var box := AABB(); var first := true
	for c in _all(n, "MeshInstance3D"):
		var mi := c as MeshInstance3D
		var bb: AABB = mi.global_transform * mi.get_aabb()
		if first: box = bb; first = false
		else: box = box.merge(bb)
	return box
func _initialize() -> void:
	rt = Node3D.new(); get_root().add_child(rt); env_setup()
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true; cam.far = 400.0
	for i in range(-3, 3):
		for k in range(-3, 3): inst("lw_paving_4x4", Vector3(4.0 * i + 2.0, 0, 4.0 * k + 2.0), 90.0 * ((i * 7 + k * 3) % 4))
	var lp := Vector3(-5, 0, -4); inst("lw_lamp_bowl", lp); lamp_light(lp)
	var only := OS.get_environment("ENEMIES")
	var names := ["wickrunner", "plinth_guard", "banner_kite", "seneschal"] if only == "" else Array(only.split(","))
	for nm in names:
		shots.append(["enemy", nm])
	if OS.get_environment("LINEUP") != "0": shots.append(["lineup", ""])
func place_enemy(nm: String) -> void:
	if en: en.queue_free()
	en = (load(E + nm + ".glb") as PackedScene).instantiate(); rt.add_child(en); en.rotation_degrees.y = 0
	if nm == "banner_kite": en.position.y = 2.6   # flyer: origin = body; the game holds it at 2.5-3.5 m
	ap = _all(en, "AnimationPlayer")[0]
var queue: Array = []
func _process(_d: float) -> bool:
	if wait > 0:
		wait -= 1
		if wait == 0:
			var q = queue.pop_front()
			get_root().get_texture().get_image().save_png("res://dive_shots/%s.png" % q[1]); print("SHOT ", q[1])
		return false
	if queue.size() > 0:
		var q = queue[0]
		if q.size() > 2:
			ap.play(q[2]); ap.seek(q[3], true); ap.pause()
		wait = 4
		return false
	si += 1
	if si >= shots.size(): print("EN DONE"); return true
	var s = shots[si]
	if s[0] == "enemy":
		place_enemy(s[1])
		var bb := aabb_of(en); var h := maxf(bb.size.y, 0.5); var w := maxf(bb.size.x, bb.size.z)
		var tgt := Vector3(0, bb.position.y + bb.size.y * 0.5, 0); var d := maxf(h, w) * 1.9 + 0.6
		cam.fov = 45.0; cam.look_at_from_position(tgt + Vector3(d * 0.38, d * 0.2, d * 0.9), tgt)
		print("AABB ", s[1], " ", bb)
		for clip in ap.get_animation_list():
			var a := ap.get_animation(clip); var loop := a.loop_mode != Animation.LOOP_NONE
			print("CLIP ", clip, " len=", a.length, " loop=", loop)
			for f in fracs(clip, loop):
				queue.append(["pose", "en_%s__%s__%02d" % [s[1], clip, int(round(f * 100))], clip, a.length * f])
	else:
		if en: en.queue_free(); en = null
		var xs := {"jules": -3.2, "wickrunner": -1.6, "plinth_guard": 0.0, "banner_kite": 2.2, "seneschal": 4.9}
		for k in xs:
			var path: String = "res://jules.glb" if k == "jules" else E + k + ".glb"
			var n: Node3D = (load(path) as PackedScene).instantiate(); rt.add_child(n); n.position = Vector3(xs[k], 2.6 if k == "banner_kite" else 0.0, 0)
			var p: AnimationPlayer = _all(n, "AnimationPlayer")[0]
			var c: String = "jules_idle_relaxed" if k == "jules" else k + "_idle"
			p.play(c); p.seek(0.0, true); p.pause()
		var pole := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(0.05, 1.0, 0.05); pole.mesh = bm; rt.add_child(pole); pole.position = Vector3(-4.6, 0.5, 0)
		var pm := StandardMaterial3D.new(); pm.albedo_color = Color(0.9, 0.2, 0.2); pole.material_override = pm
		cam.fov = 40.0; cam.look_at_from_position(Vector3(0.9, 1.9, 11.5), Vector3(0.9, 1.5, 0))
		queue.append(["shot", "en_lineup_with_jules"])
	return false
