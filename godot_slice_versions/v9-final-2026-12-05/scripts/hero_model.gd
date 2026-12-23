class_name HeroModel
extends PersonModel
## v6 (F1): the detailed 3D Jules / Mara from Graphy 2 (art-work/characters/3d/*.glb,
## 55-bone rig, 38 face shapes, 5 mocap clips). Drop-in for PersonModel: same
## animate()/skate_pose()/gesture()/punch()/sitting/carry/talking API, so the
## player, NPC and story code don't change. Things the mocap doesn't have
## (sitting, carrying, waving, punching) are posed in code on top of the clip.
##
## Cheaper fallbacks: on the low quality setting / the web build, PersonModel.create()
## doesn't use this class at all. Past FAR_SWAP metres the low-poly PersonModel
## twin is shown instead, and the face stops updating past FACE_DIST.

const FAR_SWAP := 45.0
const FACE_DIST := 16.0
const SKATE_YAW := -1.21        # turns the skate-push clip so it travels along the board
const WALK_CLIP_SPEED := 0.85   # m/s covered by one walk cycle at speed_scale 1
const RUN_CLIP_SPEED := 3.8

var hero := "jules"             # "jules" | "mara" | "theo" (theo only behind theo_enabled())
var face: JulesFace
var _pivot: Node3D
var _glb: Node3D
var _ap: AnimationPlayer
var _skel: Skeleton3D
var _twin: PersonModel
var _clip := ""
var _skating := false
var _gesture := 0.0
var _punch := 0.0
var _far := false
var _talk_t := 0.0
var _bones := {}
var hold_expression := ""      # photo mode: keep this face (e.g. "laugh") until cleared

## true when the detailed models may be used (not on low quality / web / compatibility renderer)
static func allowed() -> bool:
	if OS.has_feature("web") or RenderingServer.get_current_rendering_method() != "forward_plus":
		return false
	var args := OS.get_cmdline_user_args()
	if "--no-hero" in args or "--quality=low" in args:
		return false
	for a in args:
		if a.begins_with("--quality="):
			return true
	var cf := ConfigFile.new()
	if cf.load("user://settings.cfg") == OK and cf.get_value("graphics", "quality", "high") == "low":
		return false
	return ResourceLoader.exists("res://assets/characters/jules/jules.glb")

## Theo's 3D look is Graphy 2's proposal and waits on Peyton's review, so it is OFF by default.
## Turn it on with `-- --theo3d` or `[graphics] theo_3d=true` in user://settings.cfg.
static func theo_enabled() -> bool:
	if not allowed():
		return false
	if "--theo3d" in OS.get_cmdline_user_args():
		return true
	var cf := ConfigFile.new()
	return cf.load("user://settings.cfg") == OK and bool(cf.get_value("graphics", "theo_3d", false))

## Set to false (or run with HERO_NO_HAIR_SHADOW=1) to stop the hair cards casting shadows on the face.
static var hair_cards_cast_shadow := true

func build() -> PersonModel:
	var P := hero.capitalize()
	_pivot = Node3D.new()
	_pivot.name = "HeroPivot"
	add_child(_pivot)
	_glb = (load("res://assets/characters/%s/%s.glb" % [hero, hero]) as PackedScene).instantiate()
	_pivot.add_child(_glb)
	_ap = _glb.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	_skel = _glb.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	for a in _ap.get_animation_list():
		var an := _ap.get_animation(a)
		an.loop_mode = Animation.LOOP_NONE if a.ends_with("skate_push") else Animation.LOOP_LINEAR
	_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for b in ["pelvis", "spine_01", "spine_03", "head", "clavicle_l", "thigh_l", "thigh_r", "calf_l", "calf_r", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "clavicle_r"]:
		_bones[b] = _skel.find_bone(b)
	_materials(P)
	face = JulesFace.new()
	face.model_root = _glb
	_glb.add_child(face)
	# low-poly twin for distance (built from the same look values)
	_twin = PersonModel.new()
	for k in ["body_color", "accent", "skin", "hair", "pants", "shoes", "hat", "hair_style", "outfit", "accessory", "bottom", "backpack", "eye_color", "brow"]:
		_twin.set(k, get(k))
	_twin.height = 1.05 if hero == "theo" else 1.0
	_twin.build()
	_twin.visible = false
	add_child(_twin)
	if display_name != "":
		_name_label = Label3D.new()
		_name_label.text = display_name
		_name_label.font_size = 40
		_name_label.pixel_size = 0.0055
		_name_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_name_label.position = Vector3(0, {"jules": 2.05, "theo": 2.0}.get(hero, 1.9), 0)
		_name_label.modulate = accent
		_name_label.outline_size = 10
		_name_label.outline_modulate = Color(0.1, 0.05, 0.2)
		_name_label.visibility_range_end = 45.0
		add_child(_name_label)
	_play("%s_idle_relaxed" % hero, 0.0)
	_ap.advance(0.5)   # shot notes Dec 5 #6: pose the idle at once, so a model nobody ticks (lineups) isn't in bind pose
	return self

## Material setup from art-work/proposed_for_gamer_grok/characters_3d/README.md §2
func _materials(P: String) -> void:
	var dir := "res://assets/characters/%s/" % hero
	var flow: Texture2D = load(dir + "%s_hair_cards_flow.png" % hero) if ResourceLoader.exists(dir + "%s_hair_cards_flow.png" % hero) else null
	var sss: Texture2D = load(dir + "%s_face_sss.png" % hero) if ResourceLoader.exists(dir + "%s_face_sss.png" % hero) else null
	for node in _glb.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var nm := String(mi.name)
		mi.visibility_range_end = FAR_SWAP + 5.0
		if nm.contains("Mouth") or nm.contains("Lashes") or nm.contains("Brow") or nm.contains("Eye"):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if nm.contains("HairCards") and (not hair_cards_cast_shadow or OS.get_environment("HERO_NO_HAIR_SHADOW") != ""):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for s in mi.mesh.get_surface_count():
			var src: Material = mi.mesh.surface_get_material(s)
			if not (src is StandardMaterial3D):
				continue
			var m: StandardMaterial3D = src.duplicate()
			mi.set_surface_override_material(s, m)
			if nm == P + "_Body":
				m.subsurf_scatter_enabled = true
				m.subsurf_scatter_skin_mode = true
				m.subsurf_scatter_strength = 0.35
				m.metallic_specular = 0.35
				m.metallic = 0.0
				m.normal_scale = 1.0
				m.rim_enabled = true
				m.rim = 0.15
				m.rim_tint = 1.0
				# v9 (characters_3d README §2, Dec 5): warm self-fill keeps dark skin its own hue in shade
				m.emission_enabled = true
				m.emission_texture = m.albedo_texture
				m.emission = Color(1.0, 0.86, 0.72)
				m.emission_energy_multiplier = 0.06
				if String(m.resource_name).contains("Face"):
					m.subsurf_scatter_strength = 0.5
					if sss:
						m.subsurf_scatter_texture = sss
			elif nm.begins_with(P + "_Eye"):
				m.roughness = 0.08
				m.clearcoat_enabled = true
				m.clearcoat = 1.0
				m.clearcoat_roughness = 0.02
				m.metallic_specular = 0.6
			elif nm.contains("HairCards"):
				m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				m.alpha_scissor_threshold = 0.42
				m.cull_mode = BaseMaterial3D.CULL_DISABLED
				m.roughness = 0.7
				m.metallic_specular = 0.1
				if flow:
					m.anisotropy_enabled = true
					m.anisotropy = 0.6
					m.anisotropy_flowmap = flow
			elif nm.contains("BrowStrands"):
				m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				m.alpha_scissor_threshold = 0.22
				m.cull_mode = BaseMaterial3D.CULL_DISABLED
			elif nm.contains("Brow"):
				m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				m.alpha_scissor_threshold = 0.35
				m.cull_mode = BaseMaterial3D.CULL_DISABLED
				m.roughness = 0.7
			elif nm.contains("Lashes"):
				m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_HASH
				m.cull_mode = BaseMaterial3D.CULL_DISABLED
				mi.visibility_range_end = 3.0   # shot notes Dec 5 #3: lash cards read as mascara past ~3 m
				mi.visibility_range_end_margin = 0.5
				mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			elif nm.contains("Cap") and not nm.contains("Caps"):
				m.normal_scale = 1.0   # shot notes Dec 5 #2: cloth normal aliasing (moire) at distance
				m.roughness = 0.55
			elif nm.contains("Hoodie") or nm.contains("Jeans") or nm.contains("Top") or nm.contains("Pants") or nm.contains("Apron"):
				m.roughness = 0.85
				m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
				if nm.contains("Hoodie"):
					m.normal_scale = 1.0
			elif nm.contains("ZipPull_Coral"):
				m.emission_enabled = true
				m.emission = Color("#FF3D6B")
				m.emission_energy_multiplier = 0.15

func _play(clip: String, blend := 0.2) -> void:
	if clip != _clip:
		_clip = clip
		_ap.play(clip, blend)

## Rotate a bone about an axis given in skeleton space (keeps the clip's pose, adds ours).
func _turn(bone: String, axis: Vector3, angle: float) -> void:
	var id: int = _bones.get(bone, -1)
	if id < 0 or absf(angle) < 0.0001:
		return
	var g := _skel.get_bone_global_pose(id)
	var parent := _skel.get_bone_parent(id)
	var pg := _skel.get_bone_global_pose(parent) if parent >= 0 else Transform3D.IDENTITY
	var ng := Basis(axis.normalized(), angle) * g.basis
	var local := pg.basis.inverse() * ng
	_skel.set_bone_pose_rotation(id, local.get_rotation_quaternion())

func _cam_dist() -> float:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	return cam.global_position.distance_to(global_position) if cam else 0.0

func _lod() -> bool:
	var d := _cam_dist()
	var far := d > FAR_SWAP
	if far != _far:
		_far = far
		_pivot.visible = not far
		_twin.visible = far
	face.set_process(d < FACE_DIST)
	return far

func animate(delta: float, speed: float) -> void:
	_skating = false
	_pivot.rotation.y = 0.0
	_pivot.position.y = 0.0
	if _lod():
		if gesture_name != "":
			gesture_t += delta
			if gesture_t >= GESTURE_TIME:
				gesture_name = ""
		_twin.sitting = sitting
		_twin.carry = carry
		_twin.talking = talking
		_twin.animate(delta, speed)
		return
	if sitting:
		_play("%s_idle_relaxed" % hero)
		_ap.speed_scale = 0.5
	elif speed < 0.2:
		_play("%s_idle_relaxed" % hero)
		_ap.speed_scale = 1.0
	elif speed < 2.7:
		_play("%s_walk" % hero)
		_ap.speed_scale = clampf(speed / WALK_CLIP_SPEED, 0.6, 2.5)
	else:
		_play("%s_run" % hero)
		_ap.speed_scale = clampf(speed / RUN_CLIP_SPEED, 0.7, 1.8)
	_ap.advance(delta)
	# poses the mocap doesn't have
	if sitting:
		_pivot.position.y = -0.47
		_turn("thigh_l", Vector3.RIGHT, -1.45)
		_turn("thigh_r", Vector3.RIGHT, -1.45)
		_turn("calf_l", Vector3.RIGHT, 1.45)
		_turn("calf_r", Vector3.RIGHT, 1.45)
		_turn("upperarm_l", Vector3.RIGHT, -0.5)
		_turn("upperarm_r", Vector3.RIGHT, -0.5)
	if carry:
		_turn("upperarm_l", Vector3.RIGHT, -1.1)
		_turn("upperarm_r", Vector3.RIGHT, -1.1)
		_turn("lowerarm_l", Vector3.RIGHT, -0.6)
		_turn("lowerarm_r", Vector3.RIGHT, -0.6)
	_arm_overrides()
	_gesture_tick(delta)
	_face_tick(delta)

## Gesture wheel poses on the real rig (on top of the idle clip).
const GESTURE_FACE := {"Thumbs Up": "smirk", "Point & Laugh": "laugh", "Victory Pose": "laugh", "Heroic Salute": "smirk",
	"Dramatic Bow": "smirk", "Shrug": "deadpan", "Fart": "shock"}

func _gesture_tick(delta: float) -> void:
	if gesture_name == "":
		return
	if _far:
		_twin.gesture_name = gesture_name
		_twin.gesture_t = gesture_t
	gesture_t += delta
	var e := gesture_env()
	var R := Vector3.RIGHT
	match gesture_name:
		"Thumbs Up":
			_turn("upperarm_r", R, -1.1 * e)
			_turn("lowerarm_r", R, -1.3 * e)
		"Point & Laugh":
			_turn("upperarm_r", R, -1.45 * e)
			_turn("spine_03", R, -0.15 * e + sin(gesture_t * 22.0) * 0.05 * e)
			_turn("upperarm_l", R, -0.4 * e)
		"Victory Pose":
			_turn("upperarm_l", Vector3.FORWARD, 2.3 * e)
			_turn("upperarm_r", Vector3.FORWARD, -2.3 * e)
			_turn("lowerarm_l", Vector3.FORWARD, 0.5 * e)
			_turn("lowerarm_r", Vector3.FORWARD, -0.5 * e)
			_turn("spine_03", R, -0.1 * e)
		"Heroic Salute":
			_turn("upperarm_r", R, -1.2 * e)
			_turn("upperarm_r", Vector3.UP, 0.6 * e)
			_turn("lowerarm_r", Vector3.UP, 1.9 * e)
			_turn("spine_03", R, -0.08 * e)
		"Dramatic Bow":
			_turn("spine_01", R, 0.55 * e)
			_turn("spine_03", R, 0.3 * e)
			_turn("upperarm_r", R, -0.8 * e)
			_turn("lowerarm_r", Vector3.UP, 0.9 * e)
			_turn("upperarm_l", R, 0.7 * e)
		"Shrug":
			_turn("clavicle_l", Vector3.FORWARD, 0.25 * e)
			_turn("clavicle_r", Vector3.FORWARD, -0.25 * e)
			_turn("lowerarm_l", R, -1.2 * e)
			_turn("lowerarm_r", R, -1.2 * e)
			_turn("head", Vector3.FORWARD, 0.15 * e)
		"Fart":
			_turn("spine_01", R, 0.25 * e)
			_turn("thigh_l", R, -0.2 * e)
			_turn("thigh_r", R, -0.2 * e)
	if face and gesture_t < GESTURE_TIME - 0.3:
		face.set_expression(GESTURE_FACE.get(gesture_name, "smirk"))
	if gesture_t >= GESTURE_TIME:
		gesture_name = ""

func _arm_overrides() -> void:
	if _gesture > 0.01:
		_turn("upperarm_r", Vector3.RIGHT, -2.5 * _gesture)
		_turn("lowerarm_r", Vector3.RIGHT, -0.4 * _gesture)
	if _punch > 0.01:
		_turn("spine_03", Vector3.UP, -0.35 * _punch)
		_turn("upperarm_r", Vector3.RIGHT, -1.5 * _punch)
	_gesture = move_toward(_gesture, 0.0, 0.08)
	_punch = move_toward(_punch, 0.0, 0.12)

func _face_tick(delta: float) -> void:
	if talking:
		_talk_t += delta
		face.set_talk_level(0.25 + 0.35 * absf(sin(_talk_t * 9.0)) * absf(sin(_talk_t * 3.1)))
	elif _talk_t > 0.0:
		_talk_t = 0.0
		face.set_talk_level(0.0)
	var want := "smirk" if mood > 0.4 else ("worried" if mood < -0.4 else "neutral")
	if mood > 0.9:
		want = "laugh"
	if gesture_name != "":
		return
	if hold_expression != "":
		want = hold_expression
	if face.expression != want:
		face.set_expression(want)

## Skateboard stance: the CMU skate-push clip, frozen on the coast frame unless pushing.
func skate_pose(delta: float, crouch: float, lean: float, push: float) -> void:
	if hero != "jules":
		# Graphy 2's handoff §7: Mara doesn't skate by default (no board, no skate clip).
		animate(delta, 0.0)
		return
	_skating = true
	if _lod():
		_twin.skate_pose(delta, crouch, lean, push)
		return
	_pivot.rotation.y = SKATE_YAW
	_pivot.position.y = -0.10
	_play("%s_skate_push" % hero, 0.15)
	var an := _ap.get_animation(_clip)
	_ap.speed_scale = 1.0
	if push > 0.0:
		_ap.seek(clampf(push, 0.0, 0.999) * an.length, true)
	else:
		_ap.seek(0.05, true)
	_turn("thigh_l", Vector3.RIGHT, -0.35 * crouch)
	_turn("thigh_r", Vector3.RIGHT, -0.35 * crouch)
	_turn("calf_l", Vector3.RIGHT, 0.6 * crouch)
	_turn("calf_r", Vector3.RIGHT, 0.6 * crouch)
	_turn("spine_01", Vector3.FORWARD, lean * 0.25)
	_arm_overrides()
	_face_tick(delta)

func clear_skate_pose() -> void:
	_skating = false
	_pivot.rotation.y = 0.0
	_pivot.position.y = 0.0
	if _twin:
		_twin.clear_skate_pose()

func play_gesture(n: String) -> void:
	super.play_gesture(n)
	if _twin:
		_twin.play_gesture(n)

func gesture(amount: float) -> void:
	_gesture = maxf(_gesture, amount)
	if _twin:
		_twin.gesture(amount)
	if not _far and _ap:
		_arm_overrides_now()

func punch(amount: float) -> void:
	_punch = maxf(_punch, amount)
	if _twin:
		_twin.punch(amount)
	if not _far and _ap:
		_arm_overrides_now()

func _arm_overrides_now() -> void:
	if _gesture > 0.01:
		_turn("upperarm_r", Vector3.RIGHT, -2.5 * _gesture)
	if _punch > 0.01:
		_turn("upperarm_r", Vector3.RIGHT, -1.5 * _punch)
