## HarborValleyWorld — demo root for the Graphy 2 World Graphics Kit (ours).
## Wires terrain, water, foliage scatter, hand-placed props (trailhead sign, creek footbridge, sodium streetlamps,
## overlook boulders), placeholder town blocks and the lighting moods from data/features.json.
## Keys: 1/2/3 = overcast / golden hour / sodium night (WorldLighting), F = fly/walk (camera).
## Districts (Dec 9): district_map (WKDistrictMap) is loaded here and shared; DistrictDressing / DistrictZoneManager /
## RouteGlint children build the six-district identity layer. Set use_districts = false for the pre-district kit.
## Town (Dec 10): TownBuilder builds Main St with real PBR shells (they replace the grey placeholder blocks while
## placeholder_town is on) plus five PNW micro-paths (alley, street-end stairs, dead end + desire path, sidewalk that
## ends, creek cut-through). Set use_town_kit = false for the exact Dec 9 behaviour.
## Academy (Dec 10, evening): AcademySetpiece adds the 007-style news screens, the Godfather backroom nook off Marquee
## Alley (booth + pendant, spy arcade cabinet, cutscene rig) and the seeded-origin trunks (districts/origin_seeds.json).
## Set use_academy_kit = false for the exact Dec 10 town behaviour.
## Harbor (Dec 11): HarborBuilder adds the Harbor End waterfront on the carved bay (organic roads from our heightmap, harbour
## water, Lantern Pier + plaza, ferry slip + docked ferry skyline, marina, Hookline Spit, the cafe + auto shop job buildings).
## Set use_harbor_kit = false to drop that layer (terrain/data still carry the bay; restore terrain/backup_pre_harbor_dec11 for pre-harbor).
extends Node3D

const KIT := "res://world_kit"
@export var placeholder_town := true
@export var spawn_props := true
@export var lamp_energy := 5.0
@export var lamp_range := 26.0

@export var use_districts := true
@export var use_town_kit := true
@export var use_academy_kit := true
@export var use_harbor_kit := true

var heightmap: WKHeightmap
var features := {}
var district_map: WKDistrictMap
var lens_material: StandardMaterial3D

func _enter_tree() -> void:
	# load shared data once, before the children's _ready()
	heightmap = WKHeightmap.load_default()
	features = JSON.parse_string(FileAccess.get_file_as_string(KIT + "/data/features.json"))
	for n in [get_node_or_null("Terrain"), get_node_or_null("Foliage")]:
		if n: n.set("heightmap", heightmap)
	var fol := get_node_or_null("Foliage")
	if fol: fol.set("features", features)
	if use_districts and FileAccess.file_exists(KIT + "/districts/district_map.json"):
		district_map = WKDistrictMap.load_default()
		if fol:
			fol.set("district_map", district_map)
			fol.set("extra_keep_out", district_map.clearings())
	else:
		for n in ["DistrictDressing", "DistrictZoneManager", "RouteGlint"]:
			var c := get_node_or_null(n)
			if c: c.queue_free()
	var tb := get_node_or_null("TownBuilder")
	if use_town_kit and tb:
		var tbs: GDScript = load(KIT + "/scripts/town_builder.gd")
		var keep: Array = tbs.clearings_from(tbs.load_layout(), placeholder_town)
		if fol and not keep.is_empty():
			var ko: Array = fol.get("extra_keep_out")
			fol.set("extra_keep_out", ko + keep)
	elif tb:
		tb.queue_free()
	var ac := get_node_or_null("AcademySetpiece")
	if use_academy_kit and ac:
		var acs: GDScript = load(KIT + "/scripts/academy_setpiece.gd")
		var keep2: Array = acs.clearings_from(acs.load_seeds())
		if fol and not keep2.is_empty():
			var ko2: Array = fol.get("extra_keep_out")
			fol.set("extra_keep_out", ko2 + keep2)
	elif ac:
		ac.queue_free()
	var hb := get_node_or_null("HarborBuilder")
	if use_harbor_kit and hb:
		var hbs: GDScript = load(KIT + "/scripts/harbor_builder.gd")
		var keep3: Array = hbs.clearings_from(hbs.load_layout())
		if fol and not keep3.is_empty():
			var ko3: Array = fol.get("extra_keep_out")
			fol.set("extra_keep_out", ko3 + keep3)
	elif hb:
		hb.queue_free()

func _ready() -> void:
	var lighting := get_node_or_null("WorldLighting")
	var terrain := get_node_or_null("Terrain")
	if lighting and terrain: lighting.terrain_material = terrain.material
	_build_water()
	if spawn_props: _place_props(lighting)
	if placeholder_town and not (use_town_kit and get_node_or_null("TownBuilder")): _build_town()
	if lighting: lighting.apply()

func y_at(x: float, z: float) -> float:
	return heightmap.height_at(x, z)

func _inst(id: String) -> Node3D:
	return (load(KIT + "/props/%s.glb" % id) as PackedScene).instantiate()

func _build_water() -> void:
	var w := (load(KIT + "/terrain/water.glb") as PackedScene).instantiate()
	w.name = "Water"; add_child(w)
	var sh: Shader = load(KIT + "/shaders/water.gdshader")
	var creek := ShaderMaterial.new(); creek.shader = sh
	var pond := ShaderMaterial.new(); pond.shader = sh
	pond.set_shader_parameter("flow", Vector2(0.02, 0.01)); pond.set_shader_parameter("scum_amount", 0.35)
	pond.set_shader_parameter("ripple_strength", 0.035); pond.set_shader_parameter("ripple_scale", 0.25); pond.set_shader_parameter("absorb_depth", 0.9)
	for mi in w.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).material_override = pond if String(mi.name).begins_with("wetland") else creek
		(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _place_props(lighting: Node) -> void:
	var props := Node3D.new(); props.name = "Props"; add_child(props)
	# trailhead sign: beside the trail start, facing the town pad
	var th: Dictionary = features.get("trailhead", {})
	if not th.is_empty():
		var pad: Array = features.get("town_pad", {}).get("centre_xz", [60.0, 40.0]) if features.has("town_pad") else [60.0, 40.0]
		var tdir := Vector2(sin(deg_to_rad(th.rot_y)), cos(deg_to_rad(th.rot_y)))
		var side := Vector2(tdir.y, -tdir.x)
		var p := Vector2(th.x, th.z) + side * 3.2 + tdir * 1.5
		var s := _inst("trailhead_sign"); s.name = "TrailheadSign"; props.add_child(s)
		var to_pad := Vector2(pad[0], pad[1]) - p
		s.position = Vector3(p.x, y_at(p.x, p.y), p.y)
		s.rotation.y = atan2(to_pad.x, to_pad.y)
	# footbridge over the creek
	var br = features.get("bridge")
	if br is Dictionary:
		var b := _inst("footbridge"); b.name = "Footbridge"; props.add_child(b)
		b.position = Vector3(br.x, float(br.y) - 0.5, br.z)
		b.rotation.y = deg_to_rad(br.rot_y)
	# sodium streetlamps along the valley road (arm reaches west over the road)
	lens_material = StandardMaterial3D.new()
	lens_material.albedo_color = Color(1.0, 0.6, 0.24)
	lens_material.emission_enabled = true; lens_material.emission = Color("#FF9A3C"); lens_material.emission_energy_multiplier = 6.0
	lens_material.roughness = 0.3
	var i := 0
	for L in features.get("lamps", []):
		var lamp := _inst("sodium_streetlamp"); lamp.name = "Streetlamp_%02d" % i; i += 1
		props.add_child(lamp)
		lamp.position = Vector3(L[0], y_at(L[0], L[2]), L[2])
		lamp.rotation.y = -PI * 0.5
		lamp.add_to_group("wk_streetlamp")
		for mi in lamp.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			for si in m.mesh.get_surface_count():
				var sm := m.mesh.surface_get_material(si)
				if sm and sm.resource_name.begins_with("sodium_lens"):
					m.set_surface_override_material(si, lens_material)
		var spot := SpotLight3D.new(); spot.name = "SodiumLight"
		spot.position = Vector3(0, 8.1, 2.75)
		spot.rotation_degrees = Vector3(-90, 0, 0)
		spot.spot_angle = 68.0; spot.spot_attenuation = 0.9; spot.spot_range = lamp_range
		spot.light_energy = lamp_energy; spot.light_color = Color("#FF9A3C")
		spot.light_volumetric_fog_energy = 1.5
		spot.set_meta("base_energy", lamp_energy)
		spot.shadow_enabled = false
		spot.add_to_group("wk_sodium_light")
		lamp.add_child(spot)
	if lighting and lighting.has_method("register_lens"): lighting.register_lens(lens_material)
	# overlook clearing: a ring of mossy boulders to sit on, framing the view to town
	var ov: Dictionary = features.get("overlook", {})
	if not ov.is_empty():
		var c := Vector2(ov.x, ov.z)
		var view: Array = ov.get("view_to", [60, 0, 40])
		var vd := (Vector2(view[0], view[2]) - c).normalized()
		var rng := RandomNumberGenerator.new(); rng.seed = 77
		for k in 7:
			var a := atan2(vd.y, vd.x) + PI * 0.55 + k * (PI * 0.9 / 6.0)   # back half of the clearing only
			var r := float(ov.get("radius_m", 18.0)) * rng.randf_range(0.75, 0.95)
			var q := c + Vector2(cos(a), sin(a)) * r
			var bo := _inst("boulder_a" if k % 2 == 0 else "boulder_b"); props.add_child(bo)
			bo.position = Vector3(q.x, y_at(q.x, q.y), q.y); bo.rotation.y = rng.randf() * TAU
			bo.scale = Vector3.ONE * rng.randf_range(0.8, 1.3)
		var fern_n := 10
		for k in fern_n:
			var a2 := rng.randf() * TAU; var r2 := float(ov.get("radius_m", 18.0)) * rng.randf_range(0.9, 1.15)
			var q2 := c + Vector2(cos(a2), sin(a2)) * r2
			var f := _inst("fern_cluster"); props.add_child(f)
			f.position = Vector3(q2.x, y_at(q2.x, q2.y), q2.y); f.rotation.y = rng.randf() * TAU

func _build_town() -> void:
	# grey-box blocks so the town edge reads at scale; Codet's world_build test town (0..120 x 0..80) is left clear.
	var town := Node3D.new(); town.name = "PlaceholderTown"; add_child(town)
	var wall := StandardMaterial3D.new(); wall.albedo_color = Color(0.56, 0.54, 0.5); wall.roughness = 0.85
	var wall2 := StandardMaterial3D.new(); wall2.albedo_color = Color(0.42, 0.33, 0.27); wall2.roughness = 0.8
	var win := StandardMaterial3D.new(); win.albedo_color = Color(0.1, 0.1, 0.1); win.emission_enabled = true
	win.emission = Color(1.0, 0.78, 0.5); win.emission_energy_multiplier = 1.2; win.roughness = 0.2
	var blocks := [[-25, 130, 18, 9, 14], [5, 140, 16, 7, 12], [35, 135, 20, 11, 16], [75, 140, 14, 8, 12], [110, 132, 22, 10, 18],
		[150, 60, 18, 8, 26], [150, 15, 16, 12, 16], [190, 100, 24, 9, 18], [-25, -60, 16, 8, 20], [20, -70, 22, 10, 14],
		[70, -60, 18, 7, 16], [115, -70, 16, 9, 20]]
	var k := 0
	for bk in blocks:
		var x: float = bk[0]; var z: float = bk[1]
		var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(bk[2], bk[3], bk[4]); mi.mesh = bm
		mi.material_override = wall if k % 3 else wall2
		mi.position = Vector3(x, y_at(x, z) + bk[3] * 0.5 - 0.05, z); town.add_child(mi)
		# a lit shop-window band facing the road side (+/-x) and the street
		var wb := MeshInstance3D.new(); var wm := BoxMesh.new(); wm.size = Vector3(bk[2] * 0.8, 1.4, bk[4] + 0.1); wb.mesh = wm
		wb.material_override = win; wb.position = mi.position + Vector3(0, -bk[3] * 0.5 + 1.6, 0); wb.add_to_group("wk_window")
		town.add_child(wb)
		k += 1
