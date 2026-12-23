extends SceneTree
# Graphy 2 scratch (NOT the game): mock of the proposed first-day look. MODE=bedroom|street|country|bench
const AW := "/workspace/college-hacker-game/art-work/"
const HE := AW + "materials/harbor_end/"
var rt: Node3D; var env: Environment; var sun: DirectionalLight3D; var cam: Camera3D
var MODE := "bedroom"; var frames := 0; var shots := []; var shot_i := 0
var _tc := {}
func img_tex(path: String, srgb := true) -> Texture2D:
	if _tc.has(path): return _tc[path]
	var im := Image.load_from_file(path)
	if im == null: push_error("missing " + path); return null
	im.generate_mipmaps(); var t := ImageTexture.create_from_image(im); _tc[path] = t; return t
func mean_lin(tex: Texture2D) -> Color:
	var im := tex.get_image(); var n := 24; var acc := Color(0,0,0,0)
	var w := im.get_width(); var h := im.get_height()
	if im.is_compressed(): return Color(0.3,0.3,0.3)
	for i in n:
		for j in n:
			var c := im.get_pixel(int((i + 0.5) * w / n), int((j + 0.5) * h / n)).srgb_to_linear(); acc += c
	return Color(acc.r / (n*n), acc.g / (n*n), acc.b / (n*n), 1.0)
## target: the wanted average sRGB colour of the surface. albedo_color = target_lin / map_mean_lin (per channel), so detail stays and the average lands on the palette hex.
func pbr(set_dir: String, id: String, res: String, tile_m: float, target := Color(-1,-1,-1), tri := true, gain_max := 2.6) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); var b := set_dir + id + "/" + id + "_"
	var ext := ".jpg"
	var dt := img_tex(b + "diff_" + res + ext)
	m.albedo_texture = dt
	if target.r >= 0.0:
		var ml := mean_lin(dt); var tl := target.srgb_to_linear()
		var g := Color(clampf(tl.r / maxf(ml.r, 0.002), 0.2, gain_max), clampf(tl.g / maxf(ml.g, 0.002), 0.2, gain_max), clampf(tl.b / maxf(ml.b, 0.002), 0.2, gain_max))
		m.albedo_color = g.linear_to_srgb()
	m.normal_enabled = true; m.normal_texture = img_tex(b + "nor_gl_" + res + ext)
	m.roughness_texture = img_tex(b + "rough_" + res + ext); m.roughness = 1.0
	if FileAccess.file_exists(b + "ao_" + res + ext): m.ao_enabled = true; m.ao_texture = img_tex(b + "ao_" + res + ext); m.ao_light_affect = 0.6
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.uv1_triplanar = tri; m.uv1_world_triplanar = tri; m.uv1_scale = Vector3.ONE / tile_m
	return m
func flat(c: Color, rough := 0.7, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_color = c; m.roughness = rough
	if emit > 0.0: m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = emit
	return m
func box(p: Node, size: Vector3, pos: Vector3, mat: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = size; mi.mesh = bm; mi.material_override = mat
	mi.position = pos; mi.rotation_degrees = rot; p.add_child(mi); return mi
func glb(path: String) -> Node3D:
	var d := GLTFDocument.new(); var st := GLTFState.new()
	if d.append_from_file(path, st) != OK: push_error("glb fail " + path); return null
	return d.generate_scene(st) as Node3D
func jules(pos: Vector3, yaw: float, sc := 1.0) -> Node3D:
	var j := glb(AW + "characters/3d/jules.glb"); var h := Node3D.new(); rt.add_child(h); h.add_child(j)
	h.position = pos; h.rotation_degrees.y = yaw; h.scale = Vector3.ONE * sc
	for ap in j.find_children("*", "AnimationPlayer", true, false):
		for a in (ap as AnimationPlayer).get_animation_list():
			if String(a).contains("idle_relaxed"): (ap as AnimationPlayer).play(a); (ap as AnimationPlayer).seek(1.5, true)
	# game skin recipe
	for mi in j.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name) == "Jules_Body":
			for s in mi.mesh.get_surface_count():
				var m: StandardMaterial3D = mi.mesh.surface_get_material(s).duplicate(); mi.set_surface_override_material(s, m)
				m.emission_enabled = true; m.emission_texture = m.albedo_texture; m.emission = Color(1.0, 0.86, 0.72); m.emission_energy_multiplier = 0.06
				m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.35
	return h
func setup_env(top: Color, hor: Color, amb: Color, amb_e: float, exp: float) -> void:
	var we := WorldEnvironment.new(); env = Environment.new(); we.environment = env; rt.add_child(we)
	var sky := Sky.new(); var sm := ProceduralSkyMaterial.new(); sm.sky_top_color = top; sm.sky_horizon_color = hor; sm.ground_horizon_color = hor; sm.ground_bottom_color = hor.darkened(0.5); sky.sky_material = sm
	env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = amb; env.ambient_light_energy = amb_e
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = exp; env.tonemap_agx_white = 8.0; env.tonemap_agx_contrast = 1.15
	env.adjustment_enabled = true; env.adjustment_contrast = 1.0; env.adjustment_saturation = 1.10; env.adjustment_color_correction = lut(0.5)
	env.ssao_enabled = true; env.ssao_radius = 1.0; env.ssao_intensity = 1.6; env.ssao_power = 1.5
	env.glow_enabled = true; env.glow_intensity = 0.5; env.glow_bloom = 0.04; env.glow_hdr_threshold = 1.0
	sun = DirectionalLight3D.new(); rt.add_child(sun); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 40.0; sun.shadow_normal_bias = 2.0
func grade(c: Color, k: float) -> Color:
	var l := c.get_luminance(); var sh := pow(1.0 - l, 2.2); var hi := pow(l, 2.0); var o := Color(c.r, c.g, c.b)
	o.r += (-0.018 * sh + 0.035 * hi) * k; o.g += (0.006 * sh + 0.018 * hi) * k; o.b += (0.03 * sh - 0.02 * hi) * k
	var mx := maxf(o.r, maxf(o.g, o.b)); var mn := minf(o.r, minf(o.g, o.b)); var g := o.get_luminance()
	o = Color(g, g, g).lerp(o, 1.0 + 0.16 * (1.0 - (mx - mn)) * k)
	o.r += 0.02 * (1.0 - o.r) * sh * k; o.g += 0.02 * (1.0 - o.g) * sh * k; o.b += 0.028 * (1.0 - o.b) * sh * k
	return Color(clampf(o.r, 0, 1), clampf(o.g, 0, 1), clampf(o.b, 0, 1))
func lut(k: float) -> ImageTexture3D:
	var n := 17; var imgs: Array[Image] = []
	for zb in n:
		var img := Image.create(n, n, false, Image.FORMAT_RGB8)
		for yg in n:
			for xr in n: img.set_pixel(xr, yg, grade(Color(float(xr)/(n-1), float(yg)/(n-1), float(zb)/(n-1)), k))
		imgs.append(img)
	var t := ImageTexture3D.new(); t.create(Image.FORMAT_RGB8, n, n, n, false, imgs); return t
func look(pos: Vector3, at: Vector3, fov: float) -> void:
	cam.position = pos; cam.fov = fov; cam.look_at(at, Vector3.UP)
# ---------------------------------------------------------------- BEDROOM (4.5 x 4.5 x 2.8 m, real game footprint, origin = room centre on the floor)
func build_bedroom() -> void:
	setup_env(Color(0.30,0.5,0.9), Color(0.85,0.86,0.9), Color(0.76,0.82,0.95), 0.55, 1.0)
	sun.rotation_degrees = Vector3(-38, 200, 0); sun.light_color = Color(1.0, 0.88, 0.7); sun.light_energy = 1.7   # 07:40-ish low morning sun through the window
	var floor_m := pbr(HE, "wood_floor_worn", "1k", 2.0, Color("#8A6A47"))
	var wall_m := pbr(HE, "white_plaster_02", "1k", 1.0, Color("#CDBE9F"))
	var base_m := flat(Color("#F2EBDD"), 0.55)
	box(rt, Vector3(4.5, 0.1, 4.5), Vector3(0, -0.05, 0), floor_m)
	box(rt, Vector3(4.5, 2.8, 0.15), Vector3(0, 1.4, -2.325), wall_m)      # back wall (window)
	box(rt, Vector3(0.15, 2.8, 4.5), Vector3(-2.325, 1.4, 0), wall_m)
	box(rt, Vector3(0.15, 2.8, 4.5), Vector3(2.325, 1.4, 0), wall_m)
	box(rt, Vector3(4.5, 0.12, 4.5), Vector3(0, 2.86, 0), flat(Color("#F4EFE6"), 0.9))    # ceiling (hidden from camera by near cull below)
	# window hole faked by emissive-free frame: bright quad sky + frame
	var win := box(rt, Vector3(1.6, 1.2, 0.04), Vector3(-0.6, 1.5, -2.23), flat(Color(0.75, 0.88, 1.0), 0.2, 2.2))
	for s in [[1.7, 0.06, 0.1, Vector3(-0.6, 2.13, -2.2)], [1.7, 0.06, 0.1, Vector3(-0.6, 0.87, -2.2)], [0.06, 1.2, 0.1, Vector3(-1.43, 1.5, -2.2)], [0.06, 1.2, 0.1, Vector3(0.23, 1.5, -2.2)], [0.04, 1.2, 0.08, Vector3(-0.6, 1.5, -2.2)]]:
		box(rt, Vector3(s[0], s[1], s[2]), s[3], base_m)
	# baseboards 0.10 h x 0.018 d, door casing not modelled
	for z in [-2.25]: box(rt, Vector3(4.5, 0.10, 0.018), Vector3(0, 0.05, z + 0.009 + 0.0), base_m)
	box(rt, Vector3(0.018, 0.10, 4.5), Vector3(-2.25 + 0.009, 0.05, 0), base_m)
	box(rt, Vector3(0.018, 0.10, 4.5), Vector3(2.25 - 0.009, 0.05, 0), base_m)
	# window light: SpotLight (warm), plus a cheap additive shaft prism
	var spot := SpotLight3D.new(); rt.add_child(spot); spot.position = Vector3(-0.6, 1.5, -2.1); spot.look_at_from_position(spot.position, Vector3(-0.2, 0.0, 0.2), Vector3.UP)
	spot.light_color = Color("#FFD9A0"); spot.light_energy = 6.0; spot.spot_range = 6.0; spot.spot_angle = 32.0; spot.spot_angle_attenuation = 1.0; spot.shadow_enabled = true
	var shaft := MeshInstance3D.new(); var pm := PrismMesh.new(); pm.size = Vector3(1.6, 3.2, 1.2); shaft.mesh = pm
	var sm := StandardMaterial3D.new(); sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; sm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.albedo_color = Color(1.0, 0.85, 0.6, 0.03); sm.cull_mode = BaseMaterial3D.CULL_DISABLED; sm.disable_receive_shadows = true; shaft.material_override = sm; shaft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shaft.position = Vector3(-0.35, 0.9, -1.0); shaft.rotation_degrees = Vector3(55, 8, 0); rt.add_child(shaft)
	# rug 2.4 x 1.7 (linen, dusty blue-grey), bed, desk
	var rug := box(rt, Vector3(2.4, 0.012, 1.7), Vector3(0.1, 0.006, 0.6), pbr(HE, "rough_linen", "1k", 0.4, Color("#6F7F92"), true))
	var bed_f := pbr(HE, "cotton_jersey", "1k", 0.3, Color("#B77A6A"))
	box(rt, Vector3(1.4, 0.3, 2.0), Vector3(1.45, 0.25, -1.1), flat(Color("#4A3B30"), 0.6))               # frame
	box(rt, Vector3(1.36, 0.2, 1.96), Vector3(1.45, 0.5, -1.1), flat(Color("#EDE6DA"), 0.9))               # mattress
	box(rt, Vector3(1.38, 0.1, 1.2), Vector3(1.45, 0.62, -0.75), bed_f, Vector3(0, 0, 0))                    # duvet
	box(rt, Vector3(0.55, 0.13, 0.35), Vector3(1.45, 0.66, -1.9), flat(Color("#F2EBDD"), 0.9))               # pillow
	var wood_d := pbr(HE, "wooden_planks", "1k", 1.0, Color("#8B6B4A"))
	box(rt, Vector3(1.8, 0.04, 0.7), Vector3(-1.2, 0.74, -1.85), wood_d); box(rt, Vector3(0.05, 0.72, 0.65), Vector3(-2.05, 0.36, -1.85), wood_d); box(rt, Vector3(0.05, 0.72, 0.65), Vector3(-0.35, 0.36, -1.85), wood_d)
	box(rt, Vector3(0.5, 0.32, 0.03), Vector3(-1.2, 1.0, -2.0), flat(Color(0.05,0.05,0.07), 0.3)); box(rt, Vector3(0.46, 0.28, 0.01), Vector3(-1.2, 1.0, -1.985), flat(Color("#33F2FF"), 0.3, 1.1))
	box(rt, Vector3(0.45, 0.04, 0.45), Vector3(-1.2, 0.46, -1.35), flat(Color("#3A3048"), 0.8)); box(rt, Vector3(0.45, 0.45, 0.04), Vector3(-1.2, 0.7, -1.12), flat(Color("#3A3048"), 0.8))
	# wall shelf with the existing hobby props
	box(rt, Vector3(1.2, 0.03, 0.22), Vector3(-1.9 + 0.0, 1.45, -2.0), wood_d)
	for pr in [["hobby/knight_figurine", Vector3(-2.2, 1.465, -2.0), 20.0], ["hobby/model_ship_built_starhawk", Vector3(-1.75, 1.465, -2.0), -15.0], ["hobby/guitar_case_acoustic", Vector3(-2.0, 0.0, -0.9), 90.0], ["hobby/practice_amp", Vector3(-1.95, 0.0, -0.1), 75.0], ["dorm/box_ifixit_M00IL8P50", Vector3(-1.85, 0.0, 0.9), 12.0], ["dorm/box_sonnet_GNZEZ75PF", Vector3(-1.88, 0.2, 0.92), -8.0]]:
		var n := glb(AW + "props/" + pr[0] + ".glb")
		if n: rt.add_child(n); n.position = pr[1]; n.rotation_degrees.y = pr[2]
	# poster (our own art-work/posters PNG as a flat quad), lamp
	var pq := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(0.62, 0.86); pq.mesh = qm
	var pmat := StandardMaterial3D.new(); pmat.albedo_texture = img_tex(AW + "posters/poster_zeus_chief_lightning_officer_1024x1408.png"); pmat.roughness = 0.6; pmat.emission_enabled = true; pmat.emission_texture = pmat.albedo_texture; pmat.emission_energy_multiplier = 0.1; pq.material_override = pmat
	pq.position = Vector3(1.95, 1.55, -2.24 + 0.1); pq.rotation_degrees = Vector3(0, 0, 0); pq.position = Vector3(1.0, 1.6, -2.24); rt.add_child(pq)
	var lampb := box(rt, Vector3(0.14, 0.02, 0.14), Vector3(-0.45, 0.78, -1.9), flat(Color("#2B2A33"), 0.4)); box(rt, Vector3(0.02, 0.32, 0.02), Vector3(-0.45, 0.94, -1.9), flat(Color("#2B2A33"), 0.4)); box(rt, Vector3(0.2, 0.14, 0.2), Vector3(-0.45, 1.14, -1.9), flat(Color("#F6D9A5"), 0.8, 1.6))
	var ol := OmniLight3D.new(); rt.add_child(ol); ol.position = Vector3(-0.45, 1.1, -1.85); ol.light_color = Color("#FFC58A"); ol.light_energy = 1.2; ol.omni_range = 3.5; ol.shadow_enabled = false
	var cl := OmniLight3D.new(); rt.add_child(cl); cl.position = Vector3(0, 2.5, 0); cl.light_color = Color("#FFE3C0"); cl.light_energy = 0.5; cl.omni_range = 5.5; cl.shadow_enabled = false
	jules(Vector3(0.0, 0.0, 0.3), 180.0, 1.0286)
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true; cam.cull_mask = 0xFFFFF
	shots = [["bedroom_A", Vector3(0.9, 1.55, 2.15), Vector3(-0.4, 0.95, -1.4), 78.0], ["bedroom_B", Vector3(-1.8, 1.65, 2.1), Vector3(0.9, 0.7, -1.6), 78.0]]
	# hide ceiling from the camera by removing it (simplest)
	for c in rt.get_children():
		if c is MeshInstance3D and c.position.y > 2.8: c.queue_free()
# ---------------------------------------------------------------- STREET at night (sodium)
func build_street() -> void:
	setup_env(Color(0.04,0.05,0.14), Color(0.18,0.16,0.32), Color(0.30,0.33,0.52), 0.78, 1.12)
	env.ambient_light_energy = 0.55; sun.light_color = Color(0.62,0.68,1.0); sun.light_energy = 0.16; sun.rotation_degrees = Vector3(-25, 60, 0)
	env.glow_intensity = 0.9; env.glow_bloom = 0.16; env.tonemap_agx_contrast = 1.25
	var road := pbr(AW + "city/textures_2k/", "asphalt_02", "2k", 3.0, Color("#4A4A4E"))
	var walk := pbr(AW + "city/textures_2k/", "concrete_pavement", "2k", 1.8, Color("#AAA59B"))
	var curb := pbr(HE, "concrete_floor_worn_001", "1k", 3.0, Color("#9A9790"))
	var brick := pbr(AW + "city/textures_2k/", "red_brick_03", "2k", 1.0, Color("#9A5A48"))
	box(rt, Vector3(40, 0.2, 9), Vector3(0, -0.1, 0), road)
	box(rt, Vector3(40, 0.16, 3.0), Vector3(0, 0.0, -6.0), walk); box(rt, Vector3(40, 0.16, 0.2), Vector3(0, 0.0, -4.6), curb)
	box(rt, Vector3(40, 6.0, 0.3), Vector3(0, 3.0, -7.6), brick)
	for i in 4:
		var x := -9.0 + i * 6.0
		box(rt, Vector3(1.6, 1.8, 0.05), Vector3(x, 2.4, -7.42), flat(Color("#FFA45A"), 0.4, 2.0))
		box(rt, Vector3(2.2, 0.5, 0.5), Vector3(x, 3.6, -7.3), flat(Color(0.35, 0.12, 0.1), 0.6))   # awning
		var wl := OmniLight3D.new(); rt.add_child(wl); wl.position = Vector3(x, 2.4, -6.4); wl.light_color = Color("#FFA45A"); wl.light_energy = 0.8; wl.omni_range = 4.0
	# lamp poles: sodium #FF9A3C
	for x in [-6.0, 6.0]:
		box(rt, Vector3(0.12, 5.0, 0.12), Vector3(x, 2.5, -5.0), flat(Color("#2B2A33"), 0.5)); box(rt, Vector3(0.1, 0.1, 1.2), Vector3(x, 5.0, -4.45), flat(Color("#2B2A33"), 0.5))
		box(rt, Vector3(0.5, 0.12, 0.28), Vector3(x, 4.93, -3.9), flat(Color("#FF9A3C"), 0.3, 6.0))
		var sp := SpotLight3D.new(); rt.add_child(sp); sp.look_at_from_position(Vector3(x, 4.85, -3.9), Vector3(x, 0.0, -3.9), Vector3.RIGHT)
		sp.light_color = Color("#FF9A3C"); sp.light_energy = 14.0; sp.spot_range = 12.0; sp.spot_angle = 62.0; sp.spot_angle_attenuation = 1.3; sp.shadow_enabled = (x > 0)
	# parked car + Jules on the sidewalk
	box(rt, Vector3(4.2, 0.9, 1.8), Vector3(-2.5, 0.65, -2.7), flat(Color("#3E5C76"), 0.25)); box(rt, Vector3(2.2, 0.6, 1.7), Vector3(-2.7, 1.4, -2.7), flat(Color("#1C2630"), 0.1))
	jules(Vector3(4.3, 0.08, -5.9), 160.0, 1.0286)
	# wet patch: smooth reflective quad (our puddle)
	var pm := flat(Color(0.04, 0.04, 0.05), 0.06); pm.metallic = 0.0; pm.metallic_specular = 0.8
	box(rt, Vector3(3.2, 0.004, 1.6), Vector3(2.0, 0.003, -1.2), pm)
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true
	shots = [["street_night_sodium", Vector3(3.5, 1.65, 2.6), Vector3(-1.0, 1.9, -6.5), 62.0]]
# ---------------------------------------------------------------- COUNTRY (day) + grass MultiMesh
const GSH := """
shader_type spatial;
uniform sampler2D g_d : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D g_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D g_r : filter_linear_mipmap, repeat_enable;
uniform sampler2D p_d : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D p_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D p_r : filter_linear_mipmap, repeat_enable;
uniform sampler2D d_d : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 c0 : source_color = vec3(0.4,0.56,0.33); uniform vec3 c1 : source_color = vec3(0.34,0.52,0.30); uniform vec3 c2 : source_color = vec3(0.55,0.58,0.32); uniform vec3 c3 : source_color = vec3(0.45,0.6,0.38);
uniform vec3 g_mean = vec3(0.3,0.25,0.1); uniform float tile_g = 2.0; uniform float tile_p = 1.0; uniform float path_w = 1.6; uniform float edge_w = 0.9; uniform float macro_scale = 35.0;
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz; }
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ return 0.55*n(p)+0.3*n(p*2.1)+0.15*n(p*4.3); }
void fragment(){
	vec2 uv = wp.xz;
	float pz = 3.0*sin(uv.x*0.07) + 1.5*sin(uv.x*0.19);
	float dist = abs(uv.y - pz) + (fbm(uv*0.9)-0.5)*1.2;                 // ragged edge
	float pm = 1.0 - smoothstep(path_w*0.5, path_w*0.5 + edge_w, dist);  // soft path edge (edge_w metres)
	float cr = 1.0 - smoothstep(path_w*0.2, path_w*0.2+0.5, abs(uv.y - pz - 0.9)); // grass crown between ruts is a hint
	vec3 g = texture(g_d, uv/tile_g).rgb; vec3 gb = texture(g_d, uv/(tile_g*3.7)+0.31).rgb; g = mix(g, gb, 0.4);
	float m = fbm(uv/macro_scale*6.0); float m2 = fbm(uv/(macro_scale*0.45)+7.0);
	vec3 tint = mix(mix(c0,c1,smoothstep(0.35,0.65,m)), mix(c2,c3,smoothstep(0.35,0.65,m2)), smoothstep(0.4,0.7,fbm(uv/(macro_scale*1.7)+3.0)));
	g = (g / g_mean) * tint; // normalise the texture to its own mean, then carry the hex range
	vec3 p = texture(p_d, uv/tile_p).rgb;
	ALBEDO = mix(g, p, pm);
	vec3 nm = mix(texture(g_n, uv/tile_g).rgb, texture(p_n, uv/tile_p).rgb, pm);
	NORMAL_MAP = nm; ROUGHNESS = mix(texture(g_r, uv/tile_g).r, texture(p_r, uv/tile_p).r, pm); SPECULAR = 0.3;
}
"""
func grass_blade_tex() -> ImageTexture:
	var im := Image.create(128, 128, true, Image.FORMAT_RGBA8); im.fill(Color(0, 0, 0, 0))
	var rng := RandomNumberGenerator.new(); rng.seed = 5
	for b in 22:
		var x0 := rng.randf_range(10, 118); var h := rng.randf_range(60, 124); var lean := rng.randf_range(-0.35, 0.35); var col := Color(0.30, 0.5, 0.2).lerp(Color(0.62, 0.72, 0.3), rng.randf())
		for y in int(h):
			var t := float(y) / h; var xx := x0 + lean * y * 0.6; var w := lerpf(3.4, 0.4, t)
			for dx in range(-int(w), int(w) + 1):
				var px := int(xx) + dx; var py := 127 - y
				if px >= 0 and px < 128 and py >= 0: im.set_pixel(px, py, col.darkened((1.0 - t) * 0.35))
	im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func build_country(grass_density := 6.0, trees := 60, with_clumps := true) -> void:
	setup_env(Color(0.2,0.5,0.98), Color(0.68,0.86,1.0), Color(0.76,0.84,1.0), 0.52, 1.0)
	sun.rotation_degrees = Vector3(-52, 150, 0); sun.light_color = Color(1.0, 0.95, 0.85); sun.light_energy = 1.55; sun.directional_shadow_max_distance = 70.0
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_depth_curve = 1.4; env.fog_aerial_perspective = 0.1; env.fog_light_color = Color(0.8,0.88,0.99); env.fog_depth_begin = 140.0; env.fog_depth_end = 380.0; env.fog_density = 1.0
	var gm := ShaderMaterial.new(); var sh := Shader.new(); sh.code = GSH; gm.shader = sh
	gm.set_shader_parameter("g_mean", Vector3(mean_lin(img_tex(HE + "leafy_grass/leafy_grass_diff_1k.jpg")).r, mean_lin(img_tex(HE + "leafy_grass/leafy_grass_diff_1k.jpg")).g, mean_lin(img_tex(HE + "leafy_grass/leafy_grass_diff_1k.jpg")).b))
	var set_tex := func(k: String, id: String, res: String, kind: String): gm.set_shader_parameter(k, img_tex(HE + id + "/" + id + "_" + kind + "_" + res + ".jpg"))
	set_tex.call("g_d", "leafy_grass", "1k", "diff"); set_tex.call("g_n", "leafy_grass", "1k", "nor_gl"); set_tex.call("g_r", "leafy_grass", "1k", "rough")
	set_tex.call("p_d", "grass_path_3", "1k", "diff"); set_tex.call("p_n", "grass_path_3", "1k", "nor_gl"); set_tex.call("p_r", "grass_path_3", "1k", "rough")
	var ground := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(400, 400); pm.subdivide_width = 4; pm.subdivide_depth = 4; ground.mesh = pm; ground.material_override = gm; rt.add_child(ground)
	var rng := RandomNumberGenerator.new(); rng.seed = 11
	var path_z := func(x: float) -> float: return 3.0 * sin(x * 0.07) + 1.5 * sin(x * 0.19)
	# grass clumps: crossed-quad MultiMesh
	var cn := 0
	if with_clumps:
		var cm := ArrayMesh.new(); var arr := []; arr.resize(Mesh.ARRAY_MAX)
		var vs := PackedVector3Array(); var uvs := PackedVector2Array(); var idx := PackedInt32Array(); var ns := PackedVector3Array()
		for q in 3:
			var a := q * PI / 3.0; var dx := cos(a) * 0.3; var dz := sin(a) * 0.3; var b := vs.size()
			vs.append_array([Vector3(-dx, 0, -dz), Vector3(dx, 0, dz), Vector3(dx, 0.5, dz), Vector3(-dx, 0.5, -dz)]); uvs.append_array([Vector2(0,1), Vector2(1,1), Vector2(1,0), Vector2(0,0)])
			for i in 4: ns.append(Vector3.UP)
			idx.append_array([b, b+1, b+2, b, b+2, b+3, b, b+2, b+1, b, b+3, b+2])
		arr[Mesh.ARRAY_VERTEX] = vs; arr[Mesh.ARRAY_TEX_UV] = uvs; arr[Mesh.ARRAY_INDEX] = idx; arr[Mesh.ARRAY_NORMAL] = ns; cm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		var bm := StandardMaterial3D.new(); bm.albedo_texture = grass_blade_tex(); bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; bm.alpha_scissor_threshold = 0.5; bm.cull_mode = BaseMaterial3D.CULL_DISABLED; bm.vertex_color_use_as_albedo = false; bm.roughness = 0.85; bm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		var area := 60.0; cn = int(area * area / 10.0 * grass_density / 10.0 * 10.0 / 10.0)   # density = clumps per 10 m^2
		cn = int(area * area / 10.0 * grass_density)
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = cm; mm.instance_count = cn
		for i in cn:
			var x := rng.randf_range(-area/2, area/2) + 12.0; var z := rng.randf_range(-area/2, area/2)
			if absf(z - path_z.call(x)) < 1.1 + rng.randf() * 0.6: z += 3.0 if z > path_z.call(x) else -3.0
			var s := rng.randf_range(0.7, 1.5)
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.8, 1.4), s)), Vector3(x, 0, z)))
		var mmi := MultiMeshInstance3D.new(); mmi.multimesh = mm; mmi.material_override = bm; mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.visibility_range_end = 45.0; mmi.visibility_range_end_margin = 8.0; mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF; rt.add_child(mmi)
	# rocks: squashed spheres, 0.15-0.6 m, MultiMesh
	var rm := SphereMesh.new(); rm.radius = 0.5; rm.height = 1.0; rm.radial_segments = 10; rm.rings = 6
	var rmat := pbr(HE, "dry_mud_field_001", "1k", 1.0, Color("#85807A"))
	var rn := 90; var rmm := MultiMesh.new(); rmm.transform_format = MultiMesh.TRANSFORM_3D; rmm.mesh = rm; rmm.instance_count = rn
	for i in rn:
		var x := rng.randf_range(-30, 42); var z := rng.randf_range(-30, 30); var s := rng.randf_range(0.15, 0.6) * (3.0 if rng.randf() < 0.04 else 1.0)
		rmm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s * 1.3, s * 0.6, s)), Vector3(x, s * 0.2, z)))
	var rmi := MultiMeshInstance3D.new(); rmi.multimesh = rmm; rmi.material_override = rmat; rmi.visibility_range_end = 70.0; rt.add_child(rmi)
	# trees: MultiMesh trunk + 3-blob canopy; real heights 6 - 14 m
	var tm := CylinderMesh.new(); tm.top_radius = 0.18; tm.bottom_radius = 0.3; tm.height = 1.0; tm.radial_segments = 8
	var cmm := SphereMesh.new(); cmm.radius = 1.0; cmm.height = 2.0; cmm.radial_segments = 12; cmm.rings = 6
	var trm := MultiMesh.new(); trm.transform_format = MultiMesh.TRANSFORM_3D; trm.mesh = tm; trm.instance_count = trees
	var crm := MultiMesh.new(); crm.transform_format = MultiMesh.TRANSFORM_3D; crm.use_colors = true; crm.mesh = cmm; crm.instance_count = trees * 2
	for i in trees:
		var x := rng.randf_range(-40, 70); var z := rng.randf_range(-45, 45)
		if absf(z - path_z.call(x)) < 6.0: z += 12.0 if z > path_z.call(x) else -12.0
		var th := lerpf(6.0, 14.0, pow(rng.randf(), 1.6)); var trunk_h := th * 0.4; var cr := th * 0.28
		trm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(th * 0.08, trunk_h * 1.1, th * 0.08)), Vector3(x, trunk_h * 0.55, z)))
		for k in 2:
			crm.set_instance_transform(i * 2 + k, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(cr * (1.0 - k * 0.25), cr * 0.85 * (1.0 - k * 0.25), cr * (1.0 - k * 0.25))), Vector3(x + rng.randf_range(-0.6, 0.6), trunk_h + cr * 0.55 + k * cr * 0.7, z + rng.randf_range(-0.6, 0.6))))
			crm.set_instance_color(i * 2 + k, [Color("#3F7A3A"), Color("#5E9443"), Color("#2F5E3F")][rng.randi() % 3])
	var tmi := MultiMeshInstance3D.new(); tmi.multimesh = trm; tmi.material_override = pbr(HE, "wooden_planks", "1k", 1.0, Color("#5A4636")); rt.add_child(tmi)
	var cmi := MultiMeshInstance3D.new(); cmi.multimesh = crm; var fm := StandardMaterial3D.new(); fm.vertex_color_use_as_albedo = true; fm.roughness = 0.9; cmi.material_override = fm; rt.add_child(cmi)
	jules(Vector3(8.0, 0.0, path_z.call(8.0)), 90.0, 1.0286)
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true; cam.far = 600.0
	shots = [["country_path", Vector3(0.5, 1.7, path_z.call(0.5) - 0.2), Vector3(24.0, 1.3, path_z.call(24.0)), 62.0], ["country_low", Vector3(4.0, 0.9, path_z.call(4.0) + 3.5), Vector3(14.0, 0.5, path_z.call(14.0) + 2.0), 62.0]]
	set_meta("cn", cn)
func _initialize() -> void:
	rt = Node3D.new(); get_root().add_child(rt)
	MODE = OS.get_environment("MODE") if OS.get_environment("MODE") != "" else "bedroom"
	match MODE:
		"bedroom": build_bedroom()
		"street": build_street()
		"country": build_country(10.0 if OS.get_environment("BENCH") != "" else 6.0)
	print("MODE ", MODE, " shots ", shots.size())
var bench := []; var bi := 0; var bt := []; var bwarm := 0; var _last := 0
func bench_setup() -> void:
	var mmis := rt.find_children("*", "MultiMeshInstance3D", true, false)
	var clumps: MultiMeshInstance3D = mmis[0]
	var full := clumps.multimesh.instance_count
	var vr := RenderingServer
	bench = [
		["base_noPost", func(): env.ssao_enabled = false; env.glow_enabled = false; env.adjustment_enabled = false; clumps.multimesh.visible_instance_count = 0; sun.shadow_enabled = true],
		["+lut_adjust", func(): env.adjustment_enabled = true],
		["+glow", func(): env.glow_enabled = true],
		["+ssao_low", func(): env.ssao_enabled = true; vr.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_VERY_LOW, true, 0.5, 2, 50.0, 300.0)],
		["+ssao_high", func(): vr.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_HIGH, true, 0.5, 2, 50.0, 300.0)],
		["+ssil", func(): env.ssil_enabled = true],
		["-ssil_-ssao_clumps_3per10m2", func(): env.ssil_enabled = false; env.ssao_enabled = false; clumps.multimesh.visible_instance_count = int(full * 0.3)],
		["clumps_6per10m2", func(): clumps.multimesh.visible_instance_count = int(full * 0.6)],
		["clumps_10per10m2", func(): clumps.multimesh.visible_instance_count = full],
		["clumps_10_noshadow_sun", func(): clumps.multimesh.visible_instance_count = full; sun.shadow_enabled = false],
		["fog_on_vs_off", func(): sun.shadow_enabled = true; env.fog_enabled = false],
	]
func _process(_d: float) -> bool:
	frames += 1
	if OS.get_environment("BENCH") != "" and MODE == "country":
		if bench.is_empty(): bench_setup(); look(shots[0][1], shots[0][2], shots[0][3]); _last = Time.get_ticks_usec(); return false
		if bi >= bench.size(): return true
		if bwarm == 0: (bench[bi][1] as Callable).call()
		bwarm += 1
		var now := Time.get_ticks_usec(); var dt := (now - _last) / 1000.0; _last = now
		if bwarm > 6: bt.append(dt)
		if bwarm >= 6 + 30:
			bt.sort(); var tot := 0.0
			for x in bt: tot += x
			print("BENCHV %-32s avg=%.1f ms  p50=%.1f" % [bench[bi][0], tot / bt.size(), bt[bt.size() / 2]]); bt = []; bwarm = 0; bi += 1
		return false
	if shot_i >= shots.size(): return true
	var s: Array = shots[shot_i]
	if frames % 12 == 1: look(s[1], s[2], s[3])
	if frames % 12 == 10:
		get_root().get_texture().get_image().save_png("/workspace/looks-pass-work/mock_%s.png" % s[0]); print("SAVED ", s[0]); shot_i += 1
	return false
