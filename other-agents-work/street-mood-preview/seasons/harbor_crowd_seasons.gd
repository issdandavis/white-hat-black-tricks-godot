@tool
class_name HarborCrowdSeasons
extends Node
## Seasonal wardrobe + weather props for the Harbor End crowd (Graphy 2 · Dec 2026, original code).
## Hooks into an existing HarborCrowdManager without changing it:
##   * re-tints every rigged agent from a per-season palette (rain shells / summer tees / flannels /
##     puffers), using the manager's shared cloth_material cache, plus quilt / plaid cloth patterns
##   * bone-attached props from seasons/props/harbor_season_props.glb (BoneAttachment3D on head /
##     spine_03): knit beanies + pompoms, scarves (ring + hanging tail), puffer collars, ball caps,
##     sunglasses, day backpacks. Fitted per body from the rig's own hair / eye / collar geometry.
##   * held open umbrellas (spring rain): right arm aimed into a hold pose after the walk clip each
##     anim tick (+ the rig's grip_r finger curl), canopy placed at the fist, shaft lengths vary so
##     neighbouring canopies stack instead of intersecting. Folded away under awnings / in chats.
##   * walking pace per season, spring awning-shelter boost when raining, far MultiMesh jacket colours.
## Driven by HarborSeasonController.apply_season(); call tick(dt) after the manager's step when you
## step the crowd manually (the node's own _process does it otherwise).

const PROPS_SCENE := preload("props/harbor_season_props.glb")
const PROP_SHADER := preload("season_prop.gdshader")

@export var crowd_path: NodePath = ^"../Populated/HarborCrowd"
@export_range(0.0, 1.0) var umbrella_share := 0.5
@export_range(0.0, 1.0) var awning_boost := 0.16
@export var props_visible_range := 60.0

const PALETTES := {
	0: {"top": ["#3F5B45", "#2C3E5A", "#8A2F2A", "#C9972F", "#4C5250", "#5E7A9A", "#C8B897", "#2F6F6A", "#6A2430", "#3A3D42"],
		"bottom": ["#2B2F3A", "#3A3C40", "#23262E", "#4A4438", "#2E3442"], "accent": ["#3F5B45", "#2C3E5A", "#B8892A", "#4A4A48"], "damp": 0.35, "quilt": 0.0, "plaid": 0.0},
	1: {"top": ["#EDEAE2", "#E8C35A", "#7FB3C9", "#D97A5B", "#9BBF8A", "#F2D8C9", "#3F6FA8", "#C94F4F", "#E6E1D3", "#5FA39A"],
		"bottom": ["#B9A77F", "#7D93AD", "#D8D2C4", "#2C3A55", "#8C7E62"], "accent": ["#EDEAE2", "#3F6FA8", "#D9A93A", "#C94F4F"], "damp": 0.0, "quilt": 0.0, "plaid": 0.0},
	2: {"top": ["#8C3B2C", "#B8862E", "#6E2A33", "#5A5E33", "#6B4A2E", "#C49A2B", "#3D5238", "#5A3550", "#9A4E2C", "#7A2E24"],
		"bottom": ["#2E3442", "#5A4632", "#222326", "#3B3A33", "#4A3B2A"], "accent": ["#B5542A", "#6B4A2B", "#3D5238", "#C49A2B"], "damp": 0.15, "quilt": 0.0, "plaid": 0.75},
	3: {"top": ["#2B3A52", "#1F2024", "#6E2A2A", "#3E4A3A", "#C7B9A0", "#8A5A2B", "#4A5568", "#9C3B2A", "#2F4F5E", "#5B3F5E"],
		"bottom": ["#23262E", "#2E2E30", "#3A3530", "#1E2128", "#3B3A40"], "accent": ["#1F2024", "#4A5568", "#8A5A2B", "#2B3A52"], "damp": 0.2, "quilt": 0.85, "plaid": 0.0},
}
const UMBRELLA_COLS := ["#2F4A35", "#26324A", "#6A2430", "#B8892A", "#3A3B3E", "#3C5A4A", "#1F2A3E"]
const KNIT_COLS := ["#D8CBB0", "#3A3D42", "#9A4E2C", "#C49A2B", "#3D5238", "#6E2A33", "#2C3E5A", "#E9E4D8", "#7A2E24", "#5A6B7A"]
const CAP_COLS := ["#2C3A55", "#C94F4F", "#EDEAE2", "#3D5238", "#B9A77F", "#1F2024"]
const PACK_COLS := ["#3F5B45", "#C9972F", "#2C3E5A", "#8A2F2A", "#4C5250", "#2F6F6A"]
## [beanie share, scarf share, collar share (of the rest), cap share, glasses share, backpack share]
const SHARES := {0: [0.0, 0.0, 0.0, 0.0, 0.0, 0.12], 1: [0.0, 0.0, 0.0, 0.32, 0.45, 0.3], 2: [0.35, 0.25, 0.0, 0.0, 0.0, 0.18], 3: [0.66, 0.64, 0.6, 0.0, 0.0, 0.05]}
const PACE := {0: 0.97, 1: 1.05, 2: 1.0, 3: 1.1}

var manager: HarborCrowdManager
var season := 0
var raining := false
var _meshes := {}
var _mat_cache := {}
var _fits := {}
var _rigs := {}          # agent instance id -> props dictionary
var _grip := {}          # bone name -> Quaternion (from a grip_r clip)
var _awning_t := 0.0
var _rng := RandomNumberGenerator.new()
var _spot_base := {}

func _ready() -> void:
	_rng.seed = 7741
	_load_meshes()

func _process(dt: float) -> void:
	if Engine.is_editor_hint() or manager == null:
		return
	if manager.paused or not manager.is_processing():
		return
	tick(dt)

func _load_meshes() -> void:
	if not _meshes.is_empty():
		return
	var root := PROPS_SCENE.instantiate()
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		_meshes[String(mi.name)] = (mi as MeshInstance3D).mesh
	root.free()

func _bind_manager() -> bool:
	if manager != null and is_instance_valid(manager):
		return true
	var n := get_node_or_null(crowd_path)
	if n == null or n.get("agents") == null:
		return false
	manager = n as HarborCrowdManager
	return manager != null

## --- season switch -------------------------------------------------------------------------

func apply_season(s: int, is_raining: bool) -> void:
	season = s
	raining = is_raining and s == 0
	if not _bind_manager():
		return
	_load_meshes()
	var pal: Dictionary = PALETTES[s]
	var agents: Array = manager.agents
	for i in agents.size():
		var a: HarborCrowdAgent = agents[i]
		_ensure_rig(a)
		_dress_agent(a, i, pal)
	_apply_far(pal)
	_apply_spots()

func _h(i: int, salt: int) -> float:
	var x := sin(float(i * 127 + salt * 311 + season * 7919) * 12.9898) * 43758.5453
	return x - floorf(x)

func _pick(arr: Array, i: int, salt: int) -> Color:
	return Color(String(arr[int(_h(i, salt) * arr.size()) % arr.size()]))

func _jitter(c: Color, i: int) -> Color:
	return Color.from_hsv(fposmod(c.h + (_h(i, 91) - 0.5) * 0.04, 1.0), clampf(c.s * (0.88 + 0.2 * _h(i, 92)), 0.0, 1.0), clampf(c.v * (0.9 + 0.16 * _h(i, 93)), 0.0, 1.0))

func _dress_agent(a: HarborCrowdAgent, i: int, pal: Dictionary) -> void:
	var top := _jitter(_pick(pal.top, i, 1), i)
	var bottom := _jitter(_pick(pal.bottom, i, 2), i + 50)
	var accent := _pick(pal.accent, i, 3)
	a.top_tint = top
	a.bottom_tint = bottom
	var R: Dictionary = _rigs[a.get_instance_id()]
	var shares: Array = SHARES[season]
	var beanie: bool = _h(i, 11) < float(shares[0])
	var scarf: bool = _h(i, 12) < float(shares[1])
	var collar: bool = not scarf and _h(i, 13) < float(shares[2])
	var cap: bool = _h(i, 14) < float(shares[3])
	var glasses: bool = _h(i, 15) < float(shares[4])
	var pack: bool = _h(i, 16) < float(shares[5])
	var plaid_on: bool = float(pal.plaid) > 0.0 and _h(i, 17) < 0.6
	var quilt_on: bool = float(pal.quilt) > 0.0 and _h(i, 18) < 0.8
	var is_gus: bool = a.body_id == "gus"
	var gus_cap: bool = is_gus and cap
	if gus_cap:
		cap = false
	# umbrellas: never on walking-pair followers; ~umbrella_share of everyone else
	var umb: bool = raining and a.buddy == null and _h(i, 19) < umbrella_share / 0.9
	R.umbrella_on = umb
	# body meshes: tints + hair / native cap visibility
	for mi in a.model.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var n := String(m.name).to_lower()
		if n.contains("cap") and not n.contains("capsule"):
			m.visible = gus_cap
			continue
		if n.ends_with("hairbun") or n.ends_with("hairtie"):
			m.visible = not (beanie or cap)
			continue
		if n.contains("backpack") or n.contains("strap_") or n.contains("apron"):
			continue      # keep the manager's choice
		var tint := Color(0, 0, 0, 0)
		var is_top := false
		if n.ends_with("_hoodie") or n.ends_with("_top") or n.ends_with("_hoodroll"):
			tint = top; is_top = true
		elif n.ends_with("_jeans") or n.ends_with("_pants"):
			tint = bottom
		elif n.ends_with("_vest"):
			tint = accent
		if tint.a <= 0.0:
			continue
		for sidx in m.mesh.get_surface_count():
			var base_mat := m.mesh.surface_get_material(sidx)
			if base_mat is StandardMaterial3D:
				var cm: ShaderMaterial = manager.cloth_material(base_mat, tint)
				cm.set_shader_parameter("damp", pal.damp)
				cm.set_shader_parameter("quilt", pal.quilt if (is_top and quilt_on) else 0.0)
				cm.set_shader_parameter("plaid", pal.plaid if (is_top and plaid_on) else 0.0)
				cm.set_shader_parameter("plaid_color", top.darkened(0.55) if _h(i, 20) < 0.5 else Color(0.12, 0.1, 0.09))
				m.set_surface_override_material(sidx, cm)
	# props
	var knit := _pick(KNIT_COLS, i, 21)
	_set_prop(R, "beanie", beanie, _mat("knit", knit))
	_set_prop(R, "pom", beanie and _h(i, 22) < 0.55, _mat("knit", _pick(KNIT_COLS, i, 23)))
	var scol := _pick(KNIT_COLS, i, 24)
	var smat := _mat("knit", scol, _pick(KNIT_COLS, i, 25) if _h(i, 26) < 0.45 else Color(0, 0, 0, 0))
	_set_prop(R, "scarf", scarf, smat)
	_set_prop(R, "tail", scarf, smat)
	_set_prop(R, "collar", collar, _mat("collar", top.darkened(0.12)))
	_set_prop(R, "cap", cap, _mat("matte", _pick(CAP_COLS, i, 27)))
	_set_prop(R, "glasses", glasses, _mat("frame", Color(0.06, 0.055, 0.05) if _h(i, 28) < 0.6 else Color(0.35, 0.22, 0.12)))
	_set_prop(R, "lenses", glasses, _mat("lens", Color(0.04, 0.045, 0.05)))
	_set_prop(R, "pack", pack, _mat("matte", _pick(PACK_COLS, i, 29)))
	_set_prop(R, "straps", pack, _mat("matte", Color(0.1, 0.1, 0.11)))
	(R.umbrella as Node3D).visible = umb
	if umb:
		(R.canopy as MeshInstance3D).material_override = _mat("canopy", _pick(UMBRELLA_COLS, i, 30))
		R.uscale = 0.9 + 0.2 * _h(i, 31)
	# pace
	if not a.has_meta("season_base_speed"):
		a.set_meta("season_base_speed", a.pref_speed)
	a.pref_speed = float(a.get_meta("season_base_speed")) * float(PACE[season])

func _set_prop(R: Dictionary, key: String, on: bool, mat: Material) -> void:
	var mi: MeshInstance3D = R.get(key)
	if mi == null:
		return
	mi.visible = on
	if on:
		mi.material_override = mat

func _mat(kind: String, col: Color, stripe := Color(0, 0, 0, 0)) -> ShaderMaterial:
	var key := "%s_%s_%s_%d_%s" % [kind, col.to_html(false), stripe.to_html(true), season, str(raining)]
	if _mat_cache.has(key):
		return _mat_cache[key]
	var m := ShaderMaterial.new()
	m.shader = PROP_SHADER
	m.set_shader_parameter("albedo", col)
	match kind:
		"canopy":
			m.set_shader_parameter("pattern", 0)
			m.set_shader_parameter("roughness_val", 0.45)
			m.set_shader_parameter("wetness", 0.8 if raining else 0.0)
		"knit":
			m.set_shader_parameter("pattern", 1)
			if stripe.a > 0.0:
				m.set_shader_parameter("stripes", 1.0)
				m.set_shader_parameter("stripe_color", stripe)
		"collar":
			m.set_shader_parameter("pattern", 3)
			m.set_shader_parameter("roughness_val", 0.42)
		"lens":
			m.set_shader_parameter("pattern", 2)
		"frame":
			m.set_shader_parameter("pattern", 3)
			m.set_shader_parameter("roughness_val", 0.3)
		_:
			m.set_shader_parameter("pattern", 3)
			m.set_shader_parameter("roughness_val", 0.75)
	_mat_cache[key] = m
	return m

func _apply_far(pal: Dictionary) -> void:
	var mmi: MultiMeshInstance3D = manager.far_mmi
	if mmi == null:
		return
	var mm := mmi.multimesh
	for i in manager.far.size():
		var w: Dictionary = manager.far[i]
		w.col = _jitter(_pick(pal.top, i + 500, 41), i + 500)
		mm.set_instance_color(i, w.col)
	var fm := mmi.material_override as ShaderMaterial
	if fm:
		fm.set_shader_parameter("wet_sheen", 0.25 if season == 0 else (0.0 if season == 1 else 0.12))
		fm.set_shader_parameter("pants_a", Color(PALETTES[season].bottom[0]))
		fm.set_shader_parameter("pants_b", Color(PALETTES[season].bottom[1]))

func _apply_spots() -> void:
	for s in manager.spots:
		if not _spot_base.has(s):
			_spot_base[s] = Vector2(s.dwell_min, s.dwell_max)
		var b: Vector2 = _spot_base[s]
		var k := 1.6 if (raining and s.spot_type == 3) else (0.8 if (season == 3 and s.spot_type != 3) else 1.0)
		s.dwell_min = b.x * k
		s.dwell_max = b.y * k

## --- per-body fitting ------------------------------------------------------------------------

func _fit_for(a: HarborCrowdAgent) -> Dictionary:
	var id: String = a.body_id
	if _fits.has(id):
		return _fits[id]
	var sk: Skeleton3D = a.skel
	var hair := AABB(); var eye := AABB(); var has_hair := false; var has_eye := false
	var top_mesh: Mesh = null
	for mi in a.model.find_children("*", "MeshInstance3D", true, false):
		var n := String(mi.name).to_lower()
		var bb: AABB = (mi as MeshInstance3D).mesh.get_aabb()
		if n.ends_with("_hair") or n.ends_with("_haircards"):
			if n.ends_with("_haircards"):
				bb = AABB(Vector3(bb.position.x * 0.7, bb.position.y, bb.position.z), Vector3(bb.size.x * 0.7, bb.size.y, bb.size.z))
			hair = bb if not has_hair else hair.merge(bb)
			has_hair = true
		elif n.ends_with("_eye_l") or n.ends_with("_eye_r"):
			eye = bb if not has_eye else eye.merge(bb)
			has_eye = true
		elif n.ends_with("_top"):
			top_mesh = (mi as MeshInstance3D).mesh
	var head_id := sk.find_bone("head")
	var neck_id := sk.find_bone("neck_01")
	var spine_id := sk.find_bone("spine_03")
	var head_rest := sk.get_bone_global_rest(head_id)
	var neck_y: float = sk.get_bone_global_rest(neck_id).origin.y
	if not has_eye:
		eye = AABB(head_rest.origin + Vector3(-0.045, 0.02, 0.1), Vector3(0.09, 0.03, 0.03))
	if not has_hair:
		hair = AABB(head_rest.origin + Vector3(-0.09, -0.05, -0.06), Vector3(0.18, 0.22, 0.2))
	var hair_top := hair.end.y
	var eye_top := eye.end.y
	var face_z := eye.end.z
	# collar + chest from the top garment: slice its vertices around the neck and the chest
	var collar := Vector3(0.11, neck_y, 0.06)     # half-width x, y, front z
	var collar_back := -0.05
	var chest_front := 0.16
	var back_z := -0.1
	if top_mesh:
		var vs: PackedVector3Array = top_mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var x1 := 0.0; var zf := -1.0; var zb := 1.0; var cf := -1.0; var bk := 1.0
		for v in vs:
			if absf(v.y - neck_y) < 0.015:
				x1 = maxf(x1, absf(v.x)); zf = maxf(zf, v.z); zb = minf(zb, v.z)
			if absf(v.y - (neck_y - 0.2)) < 0.02 and absf(v.x) < 0.08:
				cf = maxf(cf, v.z); bk = minf(bk, v.z)
		if x1 > 0.0:
			collar = Vector3(x1, neck_y, zf); collar_back = zb
		if cf > -1.0:
			chest_front = cf; back_z = bk
	var f := {}
	f.head = head_id
	f.spine = spine_id
	# beanie: unit dome (r = 1, cuff bottom at -0.32, crown 1.10) fitted over the hair, cuff above the brows
	var hx := maxf(hair.size.x * 0.5, 0.075) + 0.02
	var hz := maxf(hair.size.z * 0.5, 0.085) + 0.012
	var cuff_y := eye_top + 0.018
	var ry := (hair_top + 0.03 - cuff_y) / 1.42
	var bc := Vector3(0.0, cuff_y + 0.32 * ry, hair.get_center().z - 0.004)
	var bx := Transform3D(Basis(Vector3.RIGHT, -0.16) * Basis.from_scale(Vector3(hx, ry, hz)), bc)
	f.beanie = head_rest.affine_inverse() * bx
	# ball cap: shallower crown, visor forward
	var cry := (hair_top + 0.018 - (eye_top + 0.02)) / 0.9
	var cx := Transform3D(Basis(Vector3.RIGHT, -0.06) * Basis.from_scale(Vector3(hx * 1.02, cry, hz * 1.02)), Vector3(0, eye_top + 0.02 + 0.16 * cry, hair.get_center().z))
	f.cap = head_rest.affine_inverse() * cx
	# sunglasses: bridge just in front of the eyes, scaled to the head width
	var gw := clampf(hx / 0.1, 0.85, 1.2)
	f.glasses = head_rest.affine_inverse() * Transform3D(Basis.from_scale(Vector3(gw, 1.0, gw)), Vector3(0, eye.get_center().y + 0.002, face_z + 0.012))
	# scarf ring around the collar (unit torus R = 1, tube 0.3) + tail hanging over the chest
	var spine_rest := sk.get_bone_global_rest(spine_id)
	var rx := collar.x + 0.03
	var rz := (collar.z - collar_back) * 0.5 + 0.035
	var rc := Vector3(0, collar.y - 0.005, (collar.z + collar_back) * 0.5 + 0.005)
	f.scarf = spine_rest.affine_inverse() * Transform3D(Basis.from_scale(Vector3(rx, 0.15, rz)), rc)
	f.collar = spine_rest.affine_inverse() * Transform3D(Basis.from_scale(Vector3(rx * 1.04, 0.2, rz * 1.06)), rc + Vector3(0, -0.012, 0))
	var tail_top := Vector3(0.05, collar.y - 0.035, collar.z + 0.03)
	var lean := atan2(maxf(chest_front + 0.03 - tail_top.z, 0.0), 0.26)
	f.tail = spine_rest.affine_inverse() * Transform3D(Basis(Vector3.RIGHT, -lean).rotated(Vector3.UP, 0.12), tail_top)
	# backpack: front face on the shoulder blades
	f.pack = spine_rest.affine_inverse() * Transform3D(Basis.from_scale(Vector3(clampf(collar.x / 0.11, 0.9, 1.2), 1.0, 1.0)), Vector3(0, collar.y - 0.07, back_z - 0.012))
	f.hand_len = 0.085
	_fits[id] = f
	return f

func _ensure_rig(a: HarborCrowdAgent) -> void:
	var key := a.get_instance_id()
	if _rigs.has(key):
		return
	var f := _fit_for(a)
	var sk: Skeleton3D = a.skel
	var R := {}
	var head := BoneAttachment3D.new()
	head.name = "SeasonHead"
	head.bone_name = sk.get_bone_name(f.head)
	sk.add_child(head)
	var chest := BoneAttachment3D.new()
	chest.name = "SeasonChest"
	chest.bone_name = sk.get_bone_name(f.spine)
	sk.add_child(chest)
	R.beanie = _prop_mesh(head, "Beanie", f.beanie)
	R.pom = _prop_mesh(head, "Beanie_Pom", f.beanie)
	R.cap = _prop_mesh(head, "BallCap", f.cap)
	R.glasses = _prop_mesh(head, "Sunglasses_Frame", f.glasses)
	R.lenses = _prop_mesh(head, "Sunglasses_Lenses", f.glasses)
	R.scarf = _prop_mesh(chest, "Scarf_Ring", f.scarf)
	R.collar = _prop_mesh(chest, "Scarf_Ring", f.collar)
	R.tail = _prop_mesh(chest, "Scarf_Tail", f.tail)
	R.pack = _prop_mesh(chest, "Backpack", f.pack)
	R.straps = _prop_mesh(chest, "Backpack_Straps", f.pack)
	var umb := Node3D.new()
	umb.name = "SeasonUmbrella"
	umb.top_level = true
	a.add_child(umb)
	R.umbrella = umb
	R.canopy = _prop_mesh(umb, "Umbrella_Canopy", Transform3D.IDENTITY)
	var frame_mi := _prop_mesh(umb, "Umbrella_Frame", Transform3D.IDENTITY)
	frame_mi.material_override = _mat("matte", Color(0.12, 0.11, 0.1))
	R.frame = frame_mi
	(R.canopy as MeshInstance3D).visible = true
	frame_mi.visible = true
	umb.visible = false
	R.umbrella_on = false
	R.ids = {"ua": sk.find_bone("upperarm_r"), "la": sk.find_bone("lowerarm_r"), "hand": sk.find_bone("hand_r")}
	_rigs[key] = R
	if _grip.is_empty():
		_read_grip(a)

func _prop_mesh(parent: Node3D, mesh_name: String, xf: Transform3D) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = mesh_name
	mi.mesh = _meshes.get(mesh_name)
	mi.transform = xf
	mi.visible = false
	mi.visibility_range_end = props_visible_range
	mi.visibility_range_end_margin = 4.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mi)
	return mi

func _read_grip(a: HarborCrowdAgent) -> void:
	var ap: AnimationPlayer = a.ap
	var clip := ""
	for nm in ap.get_animation_list():
		if String(nm).ends_with("grip_r"):
			clip = String(nm)
	if clip == "":
		# bodies without the clip (gus) borrow it on the first body that has one
		return
	var an := ap.get_animation(clip)
	for t in an.get_track_count():
		if an.track_get_type(t) != Animation.TYPE_ROTATION_3D:
			continue
		var bone := String(an.track_get_path(t).get_concatenated_subnames())
		if bone.ends_with("_r") and (bone.begins_with("index") or bone.begins_with("middle") or bone.begins_with("ring") or bone.begins_with("pinky") or bone.begins_with("thumb")):
			_grip[bone] = an.rotation_track_interpolate(t, an.length * 0.5)

## --- per-frame: umbrella hold pose + awning shelter -------------------------------------------

func tick(dt: float) -> void:
	if manager == null:
		return
	if raining:
		_awning_t -= dt
		if _awning_t <= 0.0:
			_awning_t = 1.0
			_awning_pass()
	for a in manager.agents:
		var R: Dictionary = _rigs.get(a.get_instance_id(), {})
		if R.is_empty() or not R.umbrella_on:
			continue
		var st: String = a.state_name()
		var up: bool = a.tier < 2 and st != "CHAT_PAIR" and st != "AWNING_SHELTER"
		var u: Node3D = R.umbrella
		u.visible = up
		if not up:
			continue
		_hold_pose(a, R)

func _hold_pose(a: HarborCrowdAgent, R: Dictionary) -> void:
	var sk: Skeleton3D = a.skel
	var ids: Dictionary = R.ids
	var mb: Basis = (a.model as Node3D).global_basis.orthonormalized()
	var sb: Basis = sk.global_basis.orthonormalized()
	var to_skel := sb.inverse() * mb      # model-space direction -> skeleton space
	# model faces +Z, its right side is -X
	_aim(sk, ids.ua, ids.la, (to_skel * Vector3(-0.2, -0.86, 0.42)).normalized())
	_aim(sk, ids.la, ids.hand, (to_skel * Vector3(0.16, 0.6, 0.78)).normalized())
	for b in _grip:
		var bi := sk.find_bone(b)
		if bi >= 0:
			sk.set_bone_pose_rotation(bi, _grip[b])
	var hand_g := sk.global_transform * sk.get_bone_global_pose(ids.hand)
	var la_g := sk.global_transform * sk.get_bone_global_pose(ids.la)
	var fdir := (hand_g.origin - la_g.origin).normalized()
	var grip := hand_g.origin + fdir * 0.07 + mb.x * 0.012
	var u: Node3D = R.umbrella
	var yaw_b := Basis(Vector3.UP, atan2(mb.z.x, mb.z.z))
	var tilt := Basis(yaw_b.x, -0.17) * yaw_b          # lean the shaft back over the head
	u.global_transform = Transform3D(tilt * Basis.from_scale(Vector3(1.0, float(R.get("uscale", 1.0)), 1.0)), grip)

func _aim(sk: Skeleton3D, bone: int, child: int, want: Vector3) -> void:
	if bone < 0 or child < 0:
		return
	var gp := sk.get_bone_global_pose(bone)
	var cp := sk.get_bone_global_pose(child)
	var cur := (cp.origin - gp.origin).normalized()
	if cur.length() < 0.5 or cur.dot(want) > 0.9999:
		return
	var q := Quaternion(cur, want)
	var parent := sk.get_bone_parent(bone)
	var pg := sk.get_bone_global_pose(parent) if parent >= 0 else Transform3D.IDENTITY
	var new_g := Basis(q) * gp.basis.orthonormalized()
	var local := pg.basis.orthonormalized().inverse() * new_g
	sk.set_bone_pose_rotation(bone, local.get_rotation_quaternion())

func _awning_pass() -> void:
	for a in manager.agents:
		if a.tier >= 2 or a.buddy != null or a.follower != null or a.state_name() != "WALKING":
			continue
		if _rng.randf() > awning_boost:
			continue
		for s in manager.spots:
			if s.spot_type != 3 or not s.is_claimable():
				continue
			var sp: Vector2 = manager.slot_frame(s, 0)[0]
			if (1 if sp.x > -5.0 else -1) != a.side:
				continue
			var ahead: float = (sp.y - a.p.y) * a.dir
			if ahead > 2.0 and ahead < 18.0:
				a.go_to_spot(s)
				break

## Counts for logs / HUD.
func stats() -> Dictionary:
	var d := {"umbrellas": 0, "umbrellas_up": 0, "beanies": 0, "scarves": 0, "collars": 0, "caps": 0, "glasses": 0, "packs": 0, "agents": 0}
	if manager == null:
		return d
	for a in manager.agents:
		var R: Dictionary = _rigs.get(a.get_instance_id(), {})
		if R.is_empty():
			continue
		d.agents += 1
		if R.umbrella_on: d.umbrellas += 1
		if (R.umbrella as Node3D).visible: d.umbrellas_up += 1
		if (R.beanie as Node3D).visible: d.beanies += 1
		if (R.scarf as Node3D).visible: d.scarves += 1
		if (R.collar as Node3D).visible: d.collars += 1
		if (R.cap as Node3D).visible: d.caps += 1
		if (R.glasses as Node3D).visible: d.glasses += 1
		if (R.pack as Node3D).visible: d.packs += 1
	return d

func rig_of(a: Node) -> Dictionary:
	return _rigs.get(a.get_instance_id(), {})
