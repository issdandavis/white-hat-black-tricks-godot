extends Node3D
## WHITE HAT, BLACK TRICKS: title cinematic (Graphy 2, Dec 16 2026).
## Plays before the menu / Moving Day opener. About 72 s:
##   1 CampusOS cold open  2 harbor drone  3 Shore Dr glide (Gull & Grind, Hookline Auto)
##   4 Harbor State arrival (bus, Jules, skater, Mara)  5 dive-world flash  6 snap back + title card.
## Camera = AnimationPlayer value tracks on CamRig / CamTarget / Cam:fov (eased keys, hard cuts),
## plus handheld sway on the child Camera3D. Audio cues are a method track that emits audio_cue(id);
## MELON DIABLO hooks sounds to that signal (no audio files here).
## Everything else is a pure function of the animation time, so Movie Maker renders it frame-exact:
##   godot --path . --write-movie out.avi --fixed-fps 30 res://scenes/intro_cinematic.tscn -- --quality=medium
## Any key / click / pad button / tap: before the title it jumps to the title; on the title it continues.
## Use as a child before a menu: set next_scene = "" and connect finished.

signal audio_cue(id: String, time: float)
signal finished

@export var next_scene := "res://scenes/intro.tscn"
@export var skippable := true

const LENGTH := 72.0
const SNAP_T := 55.0
const TITLE_T := 57.5
const PROMPT_T := 61.0
const DIVE_IN := 49.0
const DIVE_OUT := 55.0
const DIVE := Vector3(4000, 0, 0)
const KIT := "res://assets/intro_kit/"

## audio cue list for MELON DIABLO: [time, id, what it is]
const CUES := [
	[0.05, "amb_crt_hum", "dark room, monitor hum, faint fan"],
	[0.8, "ui_typing_start", "mechanical keys, CampusOS typing loop"],
	[5.9, "ui_typing_stop", "typing ends"],
	[6.3, "ui_enter_key", "one hard Enter"],
	[6.9, "glitch_dive_tease", "digital tear, green buzz, 1 s"],
	[8.0, "music_theme_start", "main theme in, gentle, harbor morning"],
	[8.02, "amb_harbor", "waves on pilings, wind, distant gulls"],
	[11.5, "ui_location_card", "soft whoosh for the HARBOR END card"],
	[13.5, "sfx_ferry_horn_far", "ferry horn across the water"],
	[16.0, "sfx_gull_close", "a gull passes the camera"],
	[21.0, "amb_shore_drive", "street walla, a cafe door bell, shop radio"],
	[29.5, "sfx_air_wrench", "Hookline Auto bay, short air-wrench burst"],
	[35.0, "sfx_bus_brake", "bus air brakes, hiss"],
	[36.5, "ui_location_card", "whoosh for the HARBOR STATE card"],
	[38.6, "sfx_bus_doors", "bus doors fold open"],
	[42.2, "sfx_skate_rollby", "urethane wheels on concrete, close pass"],
	[45.6, "music_mara_sting", "small playful sting as Mara looks up"],
	[48.6, "glitch_dive_in", "tear into the dive world"],
	[49.0, "amb_dive_drone", "low digital drone, data chirps"],
	[54.6, "glitch_dive_out", "tear back out"],
	[55.0, "music_swell", "theme swells back over the town"],
	[57.5, "music_title_hit", "title hit"],
	[61.0, "ui_press_any_key", "soft pulse loop for the prompt"],
]

## subtitles: [start, end, speaker, text]
const SUBS := [
	[46.4, 48.6, "MARA", "...New kid. Called it."],
]

## location cards: [start, end, title, line]
const CARDS := [
	[11.5, 17.2, "HARBOR END", "a harbor town at the edge of the Pacific Northwest"],
	[36.5, 41.5, "HARBOR STATE COLLEGE", "fall term · week one"],
]

const TERM_LINES := [
	"CampusOS 3.1  ·  HarborNet terminal  ·  tty2",
	"",
	"login: jules_w",
	"password: ********",
	"> welcome, transfer student.",
	"> whoami",
	"  jules · new kid · Harbor State College",
	"> open dive://harbornet",
]

## camera keys: [time, cam_pos, look_at, fov, sway, transition]. A shot's last key sits just before the
## next shot's first key, so the change is a hard cut. transition: <0 ease in-out, 1 linear.
var CAM_KEYS := [
	# 1 cold open (UI covers the frame; camera parks at shot 2's start)
	[0.0, Vector3(-215, 27, 255), Vector3(-60, 12, -60), 50.0, 0.0, 1.0],
	# 2 harbor drone: low over teal water toward the seawall, mountains behind the town
	[8.0, Vector3(-215, 27, 255), Vector3(-60, 12, -60), 50.0, 0.35, -1.6],
	[20.999, Vector3(-70, 13, 140), Vector3(5, 5, 0), 54.0, 0.35, 1.0],
	# 3 glide in over the water and down onto Shore Drive, past Gull & Grind and Hookline Auto
	[21.0, Vector3(-14, 17, 112), Vector3(6, 3, 42), 52.0, 0.4, 2.2],
	[26.5, Vector3(-3, 3.4, 66.5), Vector3(10, 2.4, 44), 50.0, 0.55, 1.0],
	[34.999, Vector3(43, 3.2, 66.0), Vector3(48, 2.6, 41), 50.0, 0.55, 1.0],
	# 4a bus pulls in at the College Hill stop
	[35.0, Vector3(138.5, 7.4, -190.5), Vector3(148, 7.6, -202), 46.0, 0.6, -1.6],
	[40.999, Vector3(138.2, 7.35, -191.8), Vector3(145.5, 7.4, -199), 44.0, 0.6, 1.0],
	# 4b tracking Jules up the campus path; the skater cuts through
	[41.0, Vector3(139.5, 7.5, -195.3), Vector3(144.8, 7.3, -198.6), 50.0, 0.75, -1.4],
	[45.499, Vector3(132.5, 7.45, -195.6), Vector3(138.6, 7.3, -199.0), 50.0, 0.75, 1.0],
	# 4c over Mara's shoulder as he walks up
	[45.5, Vector3(126.6, 7.5, -193.9), Vector3(134.5, 7.0, -199.0), 36.0, 0.6, -1.6],
	[48.999, Vector3(126.9, 7.45, -194.1), Vector3(134.0, 7.0, -199.1), 33.0, 0.6, 1.0],
	# 5 dive world: slow orbit round the silhouette
	[49.0, DIVE + Vector3(6.5, 1.3, 5.0), DIVE + Vector3(0, 1.3, 0), 48.0, 0.25, -1.2],
	[54.999, DIVE + Vector3(-3.5, 2.6, 6.8), DIVE + Vector3(0, 1.5, 0), 44.0, 0.25, 1.0],
	# 6 snap back: high over College Hill looking down over town to the harbor; title card
	[55.0, Vector3(66, 42, -126), Vector3(-15, 0, 115), 56.0, 0.2, -1.4],
	[72.0, Vector3(54, 37, -116), Vector3(-25, 0, 125), 54.0, 0.2, 1.0],
]

var t := 0.0
var movie := false
var stills: PackedFloat32Array = []
var stills_out := ""
var done := false
var sway := 0.0
var start_t := 0.0

var world: WorldBuilder
var town: TownBuilder
var clock: DayNight
var ap: AnimationPlayer
var cam_rig: Node3D
var cam_target: Node3D
var cam: Camera3D
var dive_env: Environment
var bus: Node3D
var jules: PersonModel
var mara: PersonModel
var skater: PersonModel
var board: Node3D
var avatar: PersonModel
var ferry: Node3D
var gulls: Array = []        # [node, p0, vel, phase]
var walkers: Array = []      # [person, a, b, t0, t1, idle_yaw]
var dive_floor_mat: ShaderMaterial
var sil_mat: ShaderMaterial
var data_bits: Array = []
var glitch_mat: ShaderMaterial
var crt_mat: ShaderMaterial
# ui
var term_root: Control
var term_label: Label
var bar_top: ColorRect
var bar_bot: ColorRect
var card_box: VBoxContainer
var card_title: Label
var card_line: Label
var sub_label: Label
var title_box: Control
var prompt: Label
var skip_hint: Label
var fade: ColorRect
var dive_tag: Label

func _ready() -> void:
	movie = OS.has_feature("movie") or "--write-movie" in OS.get_cmdline_args()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--stills="):
			for s in a.substr(9).split(","):
				stills.append(s.to_float())
		elif a.begins_with("--start="):
			start_t = a.substr(8).to_float()
		elif a.begins_with("--stills_out="):
			stills_out = a.substr(13)
	_build_world()
	_build_cast()
	_build_dive()
	_build_camera()
	_build_ui()
	_build_animation()
	if stills.size() > 0:
		_run_stills.call_deferred()
	else:
		ap.play("intro")
		if start_t > 0.0:
			ap.seek(start_t, true)
		_update(start_t, 0.0)

# ---------------------------------------------------------------- world
func _build_world() -> void:
	world = WorldBuilder.new(self)
	world.build()
	var route := RouteNet.new()
	route.name = "RouteNet"
	add_child(route)
	town = TownBuilder.new(self, world, route)
	town.build()
	BlockExtras.new(world).build()
	clock = DayNight.new()
	clock.neon = world.neon_mats
	clock.lamps = world.lamps
	clock.paused = true
	add_child(clock)
	clock.setup(self)
	StreetDensity.build(town, clock.quality)
	bus = world.refs["bus"]
	bus.rotation.y = -PI / 2.0          # long axis along +Z (southbound on College Ave)
	# Harbor End job sites (world kit, original): Gull & Grind cafe + Hookline Auto, fronts on Shore Dr
	_kit("job_corner_cafe.glb", Vector3(12, 0, 38.5), 0.0)
	_kit("job_auto_shop.glb", Vector3(31.6, 0, 37.0), 0.0)
	ferry = _kit("strait_ferry.glb", Vector3(24, -0.9, 140), -PI / 2.0)

func _kit(file: String, pos: Vector3, yaw: float) -> Node3D:
	var path := KIT + file
	if not ResourceLoader.exists(path):
		push_warning("intro: missing " + path)
		var n := Node3D.new()
		add_child(n)
		return n
	var inst: Node3D = load(path).instantiate()
	add_child(inst)
	inst.position = pos
	inst.rotation.y = yaw
	return inst

# ---------------------------------------------------------------- cast
func _person(look: Dictionary) -> PersonModel:
	var p := PersonModel.create(look)
	p.build()
	add_child(p)
	return p

func _bible() -> Dictionary:
	var f := FileAccess.open("res://data/intro/witnessed_npcs.json", FileAccess.READ)
	if f == null:
		return {}
	var d = JSON.parse_string(f.get_as_text())
	var out := {}
	if d is Dictionary:
		for n in d.get("npcs", []):
			out[n["id"]] = n
	return out

const SKINS := [Color(0.93, 0.76, 0.62), Color(0.78, 0.58, 0.42), Color(0.55, 0.37, 0.25), Color(0.36, 0.24, 0.17), Color(0.86, 0.66, 0.5)]
const TOP_KEYS := ["coveralls", "rain_jacket", "hoodie", "cardigan", "jacket", "housecoat", "smock", "flannel", "sweater", "apron", "tee"]
const LEG_KEYS := ["trousers", "pants", "skirt"]
const SHOE_KEYS := ["loafers", "shoes", "boots", "sandals", "slippers"]

## NPC bible entry -> PersonModel look. Rig, clips and faces untouched: looks only recolour the shared model.
func _npc_look(n: Dictionary, idx: int) -> Dictionary:
	var pal: Dictionary = n.get("palette", {})
	var look := {"outfit": "jacket"}
	var ob: String = n.get("look", {}).get("outfit_base", "jacket")
	if ob in ["hoodie", "apron", "tracksuit", "jacket", "tee"]:
		look["outfit"] = ob
	for k in TOP_KEYS:
		if pal.has(k):
			look["body_color"] = Color(pal[k])
			break
	for k in LEG_KEYS:
		if pal.has(k):
			look["pants"] = Color(pal[k])
			if k == "skirt":
				look["bottom"] = "skirt"
			break
	for k in SHOE_KEYS:
		if pal.has(k):
			look["shoes"] = Color(pal[k])
			break
	if pal.has("hair"):
		look["hair"] = Color(pal["hair"])
	look["skin"] = Color(pal["skin"]) if pal.has("skin") else SKINS[idx % SKINS.size()]
	for k in pal:
		if not (k in TOP_KEYS or k in LEG_KEYS or k in SHOE_KEYS or k in ["hair", "skin"]):
			look["accent"] = Color(pal[k])
			break
	if pal.has("cap") or pal.has("beanie"):
		look["hat"] = true
	look["hair_style"] = ["short", "bun", "long", "buzz", "short"][idx % 5]
	return look

func _build_cast() -> void:
	jules = _person({"hero": "jules", "body_color": Color(0.2, 0.21, 0.24), "accent": Color(1.0, 0.42, 0.36), "shirt": Color(0.6, 0.6, 0.62), "shoes": Color(0.16, 0.16, 0.18), "skin": Color(0.62, 0.42, 0.3), "hair": Color(0.08, 0.06, 0.1), "hat": true, "outfit": "hoodie", "backpack": true, "hair_style": "swept", "pants": Color(0.13, 0.15, 0.22), "eye_color": Color(0.32, 0.2, 0.12), "brow": "arched"})
	mara = _person({"hero": "mara", "body_color": Color(1.0, 0.55, 0.25), "accent": Color(1.0, 0.3, 0.8), "skin": Color(0.9, 0.7, 0.55), "hair": Color(0.85, 0.2, 0.35), "outfit": "apron", "hair_style": "bun", "eye_color": Color(0.25, 0.45, 0.3), "brow": "arched", "shoes": Color(0.3, 0.25, 0.3)})
	var B := _bible()
	var idx := 0
	var looks := {}
	for id in B:
		looks[id] = _npc_look(B[id], idx)
		idx += 1
	# the skater is Tomas Rivera from the NPC bible (purple hoodie, orange beanie)
	skater = _person(looks.get("tomas_rivera", {"outfit": "hoodie", "body_color": Color(0.45, 0.25, 0.6), "hat": true}))
	board = Node3D.new()
	skater.add_child(board)
	var deck := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.22, 0.025, 0.8)
	deck.mesh = bm
	deck.material_override = world.mat(Color(0.12, 0.1, 0.1))
	deck.position.y = 0.09
	board.add_child(deck)
	for z in [-0.28, 0.28]:
		for x in [-0.08, 0.08]:
			var w := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = 0.028
			cm.bottom_radius = 0.028
			cm.height = 0.03
			w.mesh = cm
			w.material_override = world.mat(Color(0.95, 0.85, 0.4))
			w.rotation.z = PI / 2.0
			w.position = Vector3(x, 0.03, z)
			board.add_child(w)
	# walkers: [id, from, to, t0, t1] (they walk from->to over t0..t1 and stand at the ends)
	var W := [
		# Shore Drive, north sidewalk (z 50-52), in front of the job sites
		["sal_forty_okada", Vector3(-6, 0, 50.9), Vector3(14, 0, 50.9), 21.0, 37.0],
		["enzo_ferrante", Vector3(40, 0, 51.3), Vector3(20, 0, 51.3), 21.0, 37.0],
		["loretta_cobb", Vector3(31, 0, 50.4), Vector3(22, 0, 50.4), 22.0, 37.0],
		["freya_lindqvist", Vector3(1, 0, 51.9), Vector3(19, 0, 51.9), 21.0, 36.0],
		["malik_osei", Vector3(52, 0, 51.0), Vector3(38, 0, 51.0), 21.0, 37.0],
		["pip_navarro", Vector3(17, 0, 51.6), Vector3(17.2, 0, 51.6), 21.0, 37.0],
		# job sites
		["juno_reyes", Vector3(9.6, 0, 48.9), Vector3(9.6, 0, 48.9), 0.0, 1.0],
		["mei_lin_cho", Vector3(26.2, 0, 49.6), Vector3(26.2, 0, 49.6), 0.0, 1.0],
		["hank_delacroix", Vector3(36.6, 0, 49.4), Vector3(36.6, 0, 49.4), 0.0, 1.0],
		# campus
		["ruth_sandford", Vector3(124, 6, -201.0), Vector3(104, 6, -201.0), 35.0, 50.0],
		["priya_nair", Vector3(139.0, 6, -203.6), Vector3(139.0, 6, -203.6), 0.0, 1.0],
		["walt_pruitt", Vector3(118, 6, -198.6), Vector3(131, 6, -198.6), 38.0, 50.0],
	]
	for w in W:
		if not looks.has(w[0]):
			continue
		var p := _person(looks[w[0]])
		walkers.append([p, w[1], w[2], w[3], w[4]])
	# gulls (Graphy 2's original gull.glb)
	var gl := "res://assets/props/gull/gull.glb"
	if ResourceLoader.exists(gl):
		var dir := (Vector3(-70, 13, 140) - Vector3(-215, 27, 255)).normalized()
		var side := dir.cross(Vector3.UP).normalized()
		var rng := RandomNumberGenerator.new()
		rng.seed = 1611
		for i in 7:
			var g: Node3D = load(gl).instantiate()
			add_child(g)
			g.scale = Vector3.ONE * 1.6       # cinema cheat: a touch bigger so they read at drone distance
			var p0 := Vector3(-215, 27, 255) + dir * (28.0 + i * 16.0) + side * rng.randf_range(-11, 11) + Vector3(0, rng.randf_range(-7, -2), 0)
			gulls.append([g, p0, dir * rng.randf_range(5.0, 7.5), rng.randf() * TAU])
			var gap := g.find_child("AnimationPlayer", true, false) as AnimationPlayer
			if gap:
				var clip := "gull_glide" if i % 3 else "gull_flap"
				if gap.has_animation(clip):
					gap.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
					gap.play(clip)
		for i in 3:      # three over Shore Drive
			var g: Node3D = load(gl).instantiate()
			add_child(g)
			g.scale = Vector3.ONE * 1.3
			gulls.append([g, Vector3(4 + i * 9, 9 + i, 58), Vector3(2.2, 0, -0.4), float(i)])
			var gap2 := g.find_child("AnimationPlayer", true, false) as AnimationPlayer
			if gap2 and gap2.has_animation("gull_glide"):
				gap2.get_animation("gull_glide").loop_mode = Animation.LOOP_LINEAR
				gap2.play("gull_glide")

# ---------------------------------------------------------------- dive world (far off-map at DIVE)
func _build_dive() -> void:
	var d := Node3D.new()
	d.name = "DiveSet"
	add_child(d)
	d.position = DIVE
	dive_floor_mat = ShaderMaterial.new()
	dive_floor_mat.shader = load("res://shaders/intro/intro_dive_grid.gdshader")
	var fl := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(90, 90)
	fl.mesh = pm
	fl.material_override = dive_floor_mat
	d.add_child(fl)
	var pillar := StandardMaterial3D.new()
	pillar.albedo_color = Color(0.02, 0.06, 0.05)
	pillar.metallic = 0.6
	pillar.roughness = 0.25
	pillar.emission_enabled = true
	pillar.emission = Color(0.15, 0.9, 0.45)
	pillar.emission_energy_multiplier = 0.35
	var edge := StandardMaterial3D.new()
	edge.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	edge.albedo_color = Color(0.4, 1.0, 0.6)
	var rng := RandomNumberGenerator.new()
	rng.seed = 49
	for i in 16:
		var ang := TAU * i / 16.0 + rng.randf_range(-0.15, 0.15)
		var r := rng.randf_range(9.0, 26.0)
		var h := rng.randf_range(3.0, 15.0)
		var c := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.radial_segments = 6
		cm.rings = 1
		cm.top_radius = rng.randf_range(0.8, 2.2)
		cm.bottom_radius = cm.top_radius
		cm.height = h
		c.mesh = cm
		c.material_override = pillar
		c.position = Vector3(cos(ang) * r, h * 0.5, sin(ang) * r)
		d.add_child(c)
		var cap := MeshInstance3D.new()
		var cc := CylinderMesh.new()
		cc.radial_segments = 6
		cc.rings = 1
		cc.top_radius = cm.top_radius * 1.04
		cc.bottom_radius = cm.top_radius * 1.04
		cc.height = 0.06
		cap.mesh = cc
		cap.material_override = edge
		cap.position = c.position + Vector3(0, h * 0.5, 0)
		d.add_child(cap)
	var bit_mat := StandardMaterial3D.new()
	bit_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bit_mat.albedo_color = Color(0.45, 1.0, 0.65)
	var bm := BoxMesh.new()
	bm.size = Vector3.ONE * 0.12
	for i in 60:
		var b := MeshInstance3D.new()
		b.mesh = bm
		b.material_override = bit_mat
		d.add_child(b)
		data_bits.append([b, Vector3(rng.randf_range(-14, 14), rng.randf_range(0, 9), rng.randf_range(-14, 14)), rng.randf_range(0.4, 1.4)])
	var lbl := Label3D.new()
	lbl.text = "HARBORNET · SECTOR 0"
	lbl.font_size = 96
	lbl.pixel_size = 0.012
	lbl.modulate = Color(0.45, 1.0, 0.65, 0.85)
	lbl.outline_size = 0
	lbl.shaded = false
	lbl.position = Vector3(-1.0, 3.6, -12.0)
	d.add_child(lbl)
	# Jules's dive avatar: same hero rig/clips, silhouette material only
	sil_mat = ShaderMaterial.new()
	sil_mat.shader = load("res://shaders/intro/intro_silhouette.gdshader")
	avatar = _person({"hero": "jules", "hat": true, "outfit": "hoodie", "backpack": true, "hair_style": "swept"})
	avatar.position = DIVE
	avatar.rotation.y = 0.5
	_silhouette(avatar)
	dive_env = Environment.new()
	dive_env.background_mode = Environment.BG_COLOR
	dive_env.background_color = Color(0.004, 0.02, 0.012)
	dive_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	dive_env.ambient_light_color = Color(0.1, 0.35, 0.2)
	dive_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	dive_env.glow_enabled = true
	dive_env.glow_intensity = 0.9
	dive_env.glow_bloom = 0.15
	dive_env.glow_hdr_threshold = 0.7
	dive_env.fog_enabled = true
	dive_env.fog_light_color = Color(0.05, 0.3, 0.16)
	dive_env.fog_density = 0.025

func _silhouette(n: Node) -> void:
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
		var mi := n as MeshInstance3D
		for si in mi.mesh.get_surface_count():
			mi.set_surface_override_material(si, sil_mat)
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if n is Label3D:
		(n as Label3D).visible = false
	for c in n.get_children():
		_silhouette(c)

# ---------------------------------------------------------------- camera + animation
func _build_camera() -> void:
	cam_rig = Node3D.new()
	cam_rig.name = "CamRig"
	add_child(cam_rig)
	cam_target = Node3D.new()
	cam_target.name = "CamTarget"
	add_child(cam_target)
	cam = Camera3D.new()
	cam.name = "Cam"
	cam_rig.add_child(cam)
	cam.near = 0.08
	cam.far = 4000.0
	cam.current = true

func _build_animation() -> void:
	var anim := Animation.new()
	anim.length = LENGTH
	var tp := anim.add_track(Animation.TYPE_VALUE)
	anim.track_set_path(tp, NodePath("CamRig:position"))
	var tl := anim.add_track(Animation.TYPE_VALUE)
	anim.track_set_path(tl, NodePath("CamTarget:position"))
	var tf := anim.add_track(Animation.TYPE_VALUE)
	anim.track_set_path(tf, NodePath("CamRig/Cam:fov"))
	var ts := anim.add_track(Animation.TYPE_VALUE)
	anim.track_set_path(ts, NodePath(".:sway"))
	for k in CAM_KEYS:
		anim.track_insert_key(tp, k[0], k[1], k[5])
		anim.track_insert_key(tl, k[0], k[2], k[5])
		anim.track_insert_key(tf, k[0], k[3], k[5])
		anim.track_insert_key(ts, k[0], k[4], k[5])
	for tr in [tp, tl, tf, ts]:
		anim.value_track_set_update_mode(tr, Animation.UPDATE_CONTINUOUS)
		anim.track_set_interpolation_type(tr, Animation.INTERPOLATION_LINEAR)
	var tm := anim.add_track(Animation.TYPE_METHOD)
	anim.track_set_path(tm, NodePath("."))
	for c in CUES:
		anim.track_insert_key(tm, c[0], {"method": "_cue", "args": [c[1]]})
	var lib := AnimationLibrary.new()
	lib.add_animation("intro", anim)
	ap = AnimationPlayer.new()
	ap.name = "IntroPlayer"
	add_child(ap)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	ap.add_animation_library("", lib)

func _cue(id: String) -> void:
	audio_cue.emit(id, t)
	if movie:
		print("AUDIO_CUE %.2f %s" % [t, id])

# ---------------------------------------------------------------- per-frame
func _process(delta: float) -> void:
	if stills.size() > 0 or done:
		return
	ap.advance(delta)
	t = ap.current_animation_position if ap.is_playing() else LENGTH
	_update(t, delta)
	if t >= LENGTH - 0.0001 or not ap.is_playing():
		if movie:
			get_tree().quit()
		# otherwise hold on the title and wait for a key

func _update(time: float, delta: float) -> void:
	clock.minute = kf(time, [[0.0, 19.1 * 60.0], [55.0, 19.42 * 60.0], [72.0, 19.6 * 60.0]])
	clock.apply()
	_camera(time)
	_actors(time, delta)
	_dive(time)
	_ui(time)

func _camera(time: float) -> void:
	var look := cam_target.position
	if not cam_rig.position.is_equal_approx(look):
		cam_rig.look_at(look, Vector3.UP)
	# handheld sway: layered sines (deterministic), metres and radians
	var s := sway
	cam.position = Vector3(sin(time * 1.31) * 0.6 + sin(time * 2.9) * 0.25, sin(time * 1.73 + 1.0) * 0.45 + sin(time * 3.7) * 0.15, 0.0) * 0.06 * s
	cam.rotation = Vector3(sin(time * 0.9 + 0.3) * 0.6 + sin(time * 2.3) * 0.3, sin(time * 0.7) * 0.7 + sin(time * 1.9 + 2.0) * 0.25, sin(time * 0.5 + 1.2) * 0.5) * 0.006 * s
	var in_dive := time >= DIVE_IN and time < DIVE_OUT
	cam.environment = dive_env if in_dive else null
	cam.cull_mask = 0 if time < 7.5 else 0xFFFFF
	cam.far = 160.0 if in_dive else 4000.0

func _speed(f: Callable, time: float) -> Vector3:
	return (f.call(time + 0.05) - f.call(time - 0.05)) / 0.1

func _drive(p: PersonModel, f: Callable, time: float, delta: float, face_idle: float) -> void:
	var pos: Vector3 = f.call(time)
	var v := _speed(f, time)
	var flat := Vector2(v.x, v.z)
	p.position = pos
	if flat.length() > 0.25:
		p.rotation.y = atan2(v.x, v.z)
	else:
		p.rotation.y = face_idle
	p.animate(delta, flat.length())

func _bus_z(time: float) -> float:
	if time < 38.4:
		var u := clampf((time - 34.0) / 4.4, 0.0, 1.0)
		return lerpf(-262.0, -200.5, 1.0 - pow(1.0 - u, 3.0))
	if time < 47.0:
		return -200.5
	var w := time - 47.0
	return -200.5 + 1.2 * w * w

func _jules_at(time: float) -> Vector3:
	var door := Vector3(146.5, 6.62, -197.2)
	var curb := Vector3(144.9, 6.0, -197.8)
	if time < 39.0:
		return door
	if time < 40.2:
		var u := ss((time - 39.0) / 1.2)
		var p := door.lerp(curb, u)
		p.y = lerpf(door.y, curb.y, clampf(u * 1.4 - 0.2, 0.0, 1.0))
		return p
	var w := clampf((time - 40.2) / 8.8, 0.0, 1.0)
	var e := ss(clampf((time - 40.2) / 0.6, 0.0, 1.0))
	var x := 144.9 - 11.6 * w * lerpf(0.85, 1.0, e)
	return Vector3(x, 6.0, lerpf(-197.8, -199.2, w))

func _skater_at(time: float) -> Vector3:
	var u := clampf((time - 42.2) / 3.2, 0.0, 1.0)
	return Vector3(lerpf(132.0, 156.0, u), 6.0, -196.9)

func _walker_fn(w: Array) -> Callable:
	return func(time: float) -> Vector3:
		var u := clampf((time - w[3]) / maxf(w[4] - w[3], 0.01), 0.0, 1.0)
		return (w[1] as Vector3).lerp(w[2], u)

func _actors(time: float, delta: float) -> void:
	bus.position = Vector3(147.75, 6.0, _bus_z(time))
	jules.visible = time >= 39.0 and time < 49.0
	if jules.visible:
		_drive(jules, _jules_at, time, delta, -PI / 2.0)
	# Mara reads her phone, then looks up at the new kid
	mara.position = Vector3(129.3, 6.0, -194.5)
	var look_up := ss((time - 45.9) / 0.9)
	var jp := _jules_at(time)
	var to_j := atan2(jp.x - mara.position.x, jp.z - mara.position.z)
	mara.rotation.y = lerp_angle(-1.9, to_j, look_up * 0.8)
	mara.animate(delta, 0.0)
	# skater
	var sp := _skater_at(time)
	skater.visible = time > 41.9 and time < 45.6
	skater.position = sp
	skater.rotation.y = PI / 2.0
	board.rotation.y = 0.0
	skater.skate_pose(maxf(delta, 0.016), 0.35, -0.2, fmod(time * 0.9, 1.0) if time < 42.6 else 0.0)
	for w in walkers:
		var fn := _walker_fn(w)
		var idle_yaw := 0.0 if (w[1] as Vector3).z < 0 or (w[1] as Vector3).y > 1.0 else PI
		if (w[1] as Vector3).y > 1.0:
			idle_yaw = -PI / 2.0
		_drive(w[0], fn, time, delta, idle_yaw)
	# ferry crossing the strait, gulls gliding past the drone
	ferry.position = Vector3(62.0 - 1.1 * time, -0.9, 128.0)
	for g in gulls:
		var node: Node3D = g[0]
		var p: Vector3 = g[1] + (g[2] as Vector3) * time + Vector3(0, sin(time * 1.3 + g[3]) * 0.6, 0)
		node.position = p
		var v: Vector3 = g[2]
		node.rotation = Vector3(0, atan2(v.x, v.z), sin(time * 0.8 + g[3]) * 0.25)

func _dive(time: float) -> void:
	var lt := time - DIVE_IN
	dive_floor_mat.set_shader_parameter("pulse_t", lt)
	sil_mat.set_shader_parameter("scan_t", lt)
	for b in data_bits:
		var base: Vector3 = b[1]
		var y := fmod(base.y + lt * float(b[2]), 9.0)
		(b[0] as Node3D).position = Vector3(base.x, y, base.z)
		(b[0] as Node3D).rotation = Vector3(lt * b[2], lt * 0.7, 0)
	avatar.animate(1.0 / 30.0 if time > DIVE_IN - 1.0 and time < DIVE_OUT else 0.0, 0.0)

# ---------------------------------------------------------------- UI
func _font(names: PackedStringArray, weight := 400) -> SystemFont:
	var f := SystemFont.new()
	f.font_names = names
	f.font_weight = weight
	return f

func _label(parent: Node, size: int, col: Color, font: Font, outline := 0, outline_col := Color(0, 0, 0, 0.8)) -> Label:
	var l := Label.new()
	var ls := LabelSettings.new()
	ls.font = font
	ls.font_size = size
	ls.font_color = col
	ls.outline_size = outline
	ls.outline_color = outline_col
	l.label_settings = ls
	parent.add_child(l)
	return l

func _layer(n: int) -> CanvasLayer:
	var c := CanvasLayer.new()
	c.layer = n
	add_child(c)
	return c

func _full(c: Control) -> Control:
	c.anchor_right = 1.0
	c.anchor_bottom = 1.0
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c

func _build_ui() -> void:
	var sans := _font(["Inter", "Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans", "sans-serif"], 500)
	var heavy := _font(["Inter", "Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans", "sans-serif"], 800)
	var mono := _font(["JetBrains Mono", "Consolas", "Menlo", "DejaVu Sans Mono", "monospace"], 400)
	# CampusOS cold open
	var L4 := _layer(4)
	term_root = _full(ColorRect.new())
	(term_root as ColorRect).color = Color(0.02, 0.03, 0.035)
	L4.add_child(term_root)
	var head := _full(ColorRect.new())
	head.anchor_bottom = 0.0
	head.offset_bottom = 34
	(head as ColorRect).color = Color(0.07, 0.1, 0.1)
	term_root.add_child(head)
	var ht := _label(head, 16, Color(0.93, 0.9, 0.8), mono)
	ht.text = "  CampusOS  ·  HarborNet  ·  Harbor State College  ·  07:12"
	ht.position = Vector2(8, 7)
	term_label = _label(term_root, 30, Color(0.62, 1.0, 0.76), mono)
	term_label.position = Vector2(110, 120)
	crt_mat = ShaderMaterial.new()
	crt_mat.shader = load("res://shaders/intro/intro_crt.gdshader")
	var crt := _full(ColorRect.new())
	crt.material = crt_mat
	term_root.add_child(crt)
	# glitch (reads the screen, so it tears the terminal and the 3D frame)
	var L5 := _layer(5)
	glitch_mat = ShaderMaterial.new()
	glitch_mat.shader = load("res://shaders/intro/intro_glitch.gdshader")
	var gr := _full(ColorRect.new())
	gr.material = glitch_mat
	L5.add_child(gr)
	# letterbox, cards, subtitles, title
	var L8 := _layer(8)
	bar_top = _full(ColorRect.new()) as ColorRect
	bar_top.color = Color(0, 0, 0)
	bar_top.anchor_bottom = 0.0
	L8.add_child(bar_top)
	bar_bot = _full(ColorRect.new()) as ColorRect
	bar_bot.color = Color(0, 0, 0)
	bar_bot.anchor_top = 1.0
	L8.add_child(bar_bot)
	card_box = VBoxContainer.new()
	card_box.position = Vector2(84, 470)
	L8.add_child(card_box)
	var rule := ColorRect.new()
	rule.custom_minimum_size = Vector2(64, 3)
	rule.color = Color(1.0, 0.78, 0.38)
	card_box.add_child(rule)
	card_title = _label(card_box, 40, Color(0.98, 0.96, 0.9), heavy, 8, Color(0.05, 0.06, 0.08, 0.55))
	card_line = _label(card_box, 20, Color(0.93, 0.9, 0.82), sans, 6, Color(0.05, 0.06, 0.08, 0.55))
	sub_label = _label(L8, 24, Color(1, 1, 1), sans, 6, Color(0, 0, 0, 0.7))
	sub_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub_label.anchor_left = 0.0
	sub_label.anchor_right = 1.0
	sub_label.anchor_top = 1.0
	sub_label.anchor_bottom = 1.0
	sub_label.offset_top = -66
	sub_label.offset_bottom = -30
	# title card: "WHITE HAT," light on a dark band, "BLACK TRICKS" dark on a cream plate
	title_box = _full(Control.new())
	L8.add_child(title_box)
	var band := ColorRect.new()
	band.color = Color(0.03, 0.04, 0.05, 0.62)
	band.anchor_right = 1.0
	band.anchor_top = 0.37
	band.anchor_bottom = 0.63
	title_box.add_child(band)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.anchor_right = 1.0
	row.anchor_top = 0.395
	row.anchor_bottom = 0.53
	row.add_theme_constant_override("separation", 22)
	title_box.add_child(row)
	var wl := _label(row, 74, Color(0.97, 0.95, 0.9), heavy, 0)
	wl.text = "WHITE HAT,"
	wl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var plate := PanelContainer.new()
	var psb := StyleBoxFlat.new()
	psb.bg_color = Color(0.97, 0.95, 0.9)
	psb.content_margin_left = 18
	psb.content_margin_right = 18
	psb.content_margin_top = 2
	psb.content_margin_bottom = 4
	plate.add_theme_stylebox_override("panel", psb)
	row.add_child(plate)
	var bl := _label(plate, 74, Color(0.06, 0.07, 0.08), heavy, 0)
	bl.text = "BLACK TRICKS"
	var tag := _label(title_box, 19, Color(0.82, 0.95, 0.88), sans, 0)
	tag.text = "H A R B O R   S T A T E   C O L L E G E     ·     H A R B O R   E N D"
	tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tag.anchor_right = 1.0
	tag.anchor_top = 0.55
	tag.anchor_bottom = 0.6
	prompt = _label(L8, 22, Color(0.97, 0.95, 0.9), sans, 6, Color(0, 0, 0, 0.6))
	prompt.text = "PRESS ANY KEY"
	prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt.anchor_right = 1.0
	prompt.anchor_top = 0.74
	prompt.anchor_bottom = 0.8
	skip_hint = _label(L8, 15, Color(0.7, 0.8, 0.75), mono, 0)
	skip_hint.text = "any key: skip"
	skip_hint.anchor_left = 1.0
	skip_hint.anchor_right = 1.0
	skip_hint.offset_left = -150
	skip_hint.offset_top = 46
	dive_tag = _label(L8, 18, Color(0.45, 1.0, 0.65), mono, 0)
	dive_tag.text = "dive://harbornet  ·  link established"
	dive_tag.position = Vector2(84, 560)
	var L9 := _layer(9)
	fade = _full(ColorRect.new()) as ColorRect
	fade.color = Color(0, 0, 0, 0)
	L9.add_child(fade)

func _terminal_text(time: float) -> String:
	var full := "\n".join(TERM_LINES)
	var n := 0
	if time > 0.8:
		n = int(clampf((time - 0.8) / 5.1, 0.0, 1.0) * full.length())
	var s := full.substr(0, n)
	var blink := fmod(time, 0.9) < 0.5
	return s + ("_" if blink or (time > 0.8 and time < 5.9) else " ")

func _ui(time: float) -> void:
	var vh := get_viewport().get_visible_rect().size.y
	# cold open
	term_root.visible = time < 8.0
	term_label.text = _terminal_text(time)
	crt_mat.set_shader_parameter("t", time)
	# glitch amount: tease at 6.9, cut 7.6-8.3, dive in/out, title hit
	var g := 0.0
	g = maxf(g, _pulse(time, 6.85, 0.35) * 0.55)
	g = maxf(g, _pulse(time, 7.75, 0.55))
	g = maxf(g, _pulse(time, DIVE_IN - 0.05, 0.45))
	g = maxf(g, _pulse(time, DIVE_OUT - 0.05, 0.45))
	g = maxf(g, _pulse(time, TITLE_T, 0.25) * 0.5)
	glitch_mat.set_shader_parameter("amount", g)
	glitch_mat.set_shader_parameter("t", time)
	# letterbox in after the cold open
	var lb := ss((time - 8.0) / 1.6) * 0.11 * vh
	bar_top.offset_bottom = lb
	bar_bot.offset_top = -lb
	# location cards
	var ca := 0.0
	for c in CARDS:
		if time >= c[0] - 0.5 and time <= c[1] + 0.6:
			ca = ss((time - c[0]) / 0.6) * (1.0 - ss((time - c[1]) / 0.6))
			card_title.text = c[2]
			card_line.text = c[3]
	card_box.modulate.a = ca
	card_box.position.y = vh - 0.11 * vh - 150 + (1.0 - ca) * 8.0
	# subtitles
	var st := ""
	for s in SUBS:
		if time >= s[0] and time < s[1]:
			st = "%s:  %s" % [s[2], s[3]]
	sub_label.text = st
	# title + prompt
	var ta := ss((time - TITLE_T) / 1.4)
	title_box.modulate.a = ta
	title_box.scale = Vector2.ONE
	prompt.modulate.a = ss((time - PROMPT_T) / 0.8) * (0.55 + 0.45 * cos((time - PROMPT_T) * 3.2))
	skip_hint.modulate.a = 0.0 if movie else (ss((time - 0.6) / 0.5) * (1.0 - ss((time - 4.0) / 0.8))) * 0.7
	dive_tag.visible = time >= DIVE_IN + 0.4 and time < DIVE_OUT - 0.2
	dive_tag.position.y = vh - 0.11 * vh - 44
	# fades: in from black at the very start, white-green flash into shot 2
	var fa := 1.0 - ss(time / 0.7)
	var fc := Color(0, 0, 0)
	var fl := _pulse(time, 8.0, 0.5) * 0.6
	if fl > fa:
		fa = fl
		fc = Color(0.85, 1.0, 0.9)
	fade.color = Color(fc.r, fc.g, fc.b, fa)

func _pulse(time: float, at: float, width: float) -> float:
	var d := absf(time - at) / width
	return clampf(1.0 - d, 0.0, 1.0)

# ---------------------------------------------------------------- input / skip
func _unhandled_input(event: InputEvent) -> void:
	if movie or not skippable or done or stills.size() > 0:
		return
	var pressed: bool = (event is InputEventKey and event.pressed and not event.echo) \
		or (event is InputEventMouseButton and event.pressed) \
		or (event is InputEventJoypadButton and event.pressed) \
		or (event is InputEventScreenTouch and event.pressed)
	if not pressed:
		return
	get_viewport().set_input_as_handled()
	if t < SNAP_T:
		_cue("ui_skip")
		ap.seek(SNAP_T, true)
		t = SNAP_T
	elif t < TITLE_T:
		ap.seek(TITLE_T, true)
		t = TITLE_T
	else:
		_finish()

func _finish() -> void:
	if done:
		return
	done = true
	finished.emit()
	if next_scene != "" and get_tree().current_scene == self:
		get_tree().change_scene_to_file.call_deferred(next_scene)
	elif next_scene == "":
		queue_free()

# ---------------------------------------------------------------- stills (tools)
func _run_stills() -> void:
	ap.play("intro")
	ap.pause()
	for i in stills.size():
		var st := stills[i]
		ap.seek(st, true)
		t = st
		for f in 6:
			_update(st, 1.0 / 30.0 if f < 5 else 0.0)
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var path := "%s/still_%02d_%05.1fs.png" % [stills_out, i, st]
		img.save_png(path)
		print("STILL_OK ", path)
	get_tree().quit()

# ---------------------------------------------------------------- helpers
static func ss(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)

static func kf(time: float, keys: Array):
	if time <= keys[0][0]:
		return keys[0][1]
	for i in range(keys.size() - 1):
		var a: Array = keys[i]
		var b: Array = keys[i + 1]
		if time <= b[0]:
			var u := ss((time - a[0]) / maxf(b[0] - a[0], 0.0001))
			return lerp(a[1], b[1], u)
	return keys[keys.size() - 1][1]
