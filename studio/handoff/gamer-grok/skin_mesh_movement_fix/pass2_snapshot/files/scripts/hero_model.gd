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
const WALK_CLIP_SPEED := 0.85   # fallback only; v10 reads per-character speeds from clip_speeds.json
const RUN_CLIP_SPEED := 3.8
# v10 movement pass (art-work/proposed_for_gamer_grok/movement_animation/): speed-matched loops,
# one-shots that play once, root motion through the mixer, gesture/talk/idle clips, grip overlays.
const LOOPS := ["walk", "walk_brisk", "jog", "sprint"]
const ONE_SHOTS := ["walk_start", "walk_stop", "run_stop", "turn_l90", "turn_r90", "pivot_180", "vault", "jump", "zeus_raise", "grip_r", "grip_l", "skate_push"]
const ROOT_MOTION := ["walk_start", "walk_stop", "run_stop", "turn_l90", "turn_r90", "pivot_180", "vault"]
const IDLE_BELOW := 0.15
const HYST := 0.08
const SPEEDS_JSON := "res://assets/characters/clip_speeds.json"
static var _speed_db := {}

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
var hold_expression := ""
var loco_last := ""      # photo mode: keep this face (e.g. "laugh") until cleared
var clip_speeds := {}          # loop -> m/s at speed_scale 1 (this character)
var clip_turns := {}           # root-motion clip -> measured turn in degrees
var _shot_end := 0.0
var _shot_root := false
var _shot_yaw_mul := 1.0
var _shot_hold := false        # stay on the last frame (jump apex) until released
var grip_r := false
var grip_l := false
var _grip_pose := {"r": {}, "l": {}}   # bone id -> Quaternion (finger bones only)
var _idle_t := 0.0
var _fidget_at := 11.0
var _rng := RandomNumberGenerator.new()
var log_clips: Array = []       # tests: one-shots and loops that started
const TREE_SHOTS := ["walk_start", "walk_stop", "run_stop", "turn_l90", "turn_r90", "pivot_180"]   # pass 2: in the blend tree
var _shot_tree := false
var _shot_t := 0.0
var _shot_len := 0.0
var _shot_scale := 1.0
var loco_blend: LocoBlend       # Dec 11 movement pass: stride-matched, phase-synced loop blend (null = old cross-fades)
var _src := "ap"                # which mixer posed the body last: "ap" (AnimationPlayer) | "tree" (LocoBlend)
var skate_clips: SkateClipPlayer  # Dec 9 skate hooks: baked skate clips (empty until skate_clips.json exists)
# v11 Step B: meter posture + wear toggles (Jules only; see meter_pose.gd, CORE_LOOP_VISUAL_NOTES §1.2)
var meter_pose: MeterPose
var _zip: Node3D
var _zip_base := Transform3D.IDENTITY
var _bead: Node3D
var wear := {"kind_cold": 0, "rule_rebel": 0, "zip_step": 0, "pack_half_open": false, "bead_strap_l": false}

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
	if hero == "jules":
		_glb.scale = Vector3.ONE * JULES_SCALE     # looks pass §7: 1.75 m mesh -> 1.80 m (matches the capsule + spec)
	_ap = _glb.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	_skel = _glb.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	for a in _ap.get_animation_list():
		var an := _ap.get_animation(a)
		var base := String(a).trim_prefix(hero + "_")
		an.loop_mode = Animation.LOOP_NONE if base in ONE_SHOTS else Animation.LOOP_LINEAR   # v10: one-shots play once
	_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	# v10: root motion on the Root bone is pulled out by the mixer (so the mesh never walks off
	# the capsule) and handed to the player as root_pos / root_yaw.
	_ap.root_motion_track = NodePath(String(_ap.get_node(_ap.root_node).get_path_to(_skel)) + ":Root")
	_load_speeds()
	_cache_grips()
	# Dec 11 (Graphy 2): loops through LocoBlend unless run with -- --old-loco
	if not ("--old-loco" in OS.get_cmdline_user_args()):
		var spd := {}
		for c in clip_speeds:
			spd[c] = _loop_clip_speed(c)
		loco_blend = LocoBlend.new()
		if not loco_blend.setup(_ap, _skel, hero, spd, _ap.root_motion_track):
			loco_blend = null
	if hero == "jules":
		skate_clips = SkateClipPlayer.new()
		skate_clips.setup(_ap, hero)
	_rng.seed = hash(hero + str(get_instance_id()))
	_fidget_at = _rng.randf_range(8.0, 15.0)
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
		_name_label.add_to_group("float_label")     # looks pass: HudClean shows it only when looked at
		add_child(_name_label)
	if hero == "jules":
		_build_wear()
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
				var hi := PbrLib.pick_quality() == "high"
				m.subsurf_scatter_enabled = hi     # looks pass §7: SSS skin at High, wrap diffuse below
				if not hi:
					m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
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
				m.rim_enabled = true     # looks pass §7: soft fabric fuzz
				m.rim = 0.3
				m.rim_tint = 0.7
				if nm.contains("Hoodie"):
					m.normal_scale = 1.0
			elif nm.contains("ZipPull_Coral"):
				m.emission_enabled = true
				m.emission = Color("#FF3D6B")
				m.emission_energy_multiplier = 0.15
	# Dec 11 skin/mesh pass (Graphy 2): realistic skin shader, weave cloth, soft brows/lashes/hair cards
	HeroSkin.upgrade(_glb, hero, PbrLib.pick_quality())

func _play(clip: String, blend := 0.2) -> void:
	if clip != _clip:
		_clip = clip
		_ap.play(clip, blend)

# ------------------------------------------------------------------ v10 clip speeds + picker
## looks pass §7: Jules visual x1.0286 (1.80 m); his loop clip speeds x1.03 so the longer stride doesn't slide
const JULES_SCALE := 1.0286
const JULES_STRIDE := 1.03

func _load_speeds() -> void:
	if _speed_db.is_empty() and FileAccess.file_exists(SPEEDS_JSON):
		var d = JSON.parse_string(FileAccess.get_file_as_string(SPEEDS_JSON))
		if d is Dictionary:
			_speed_db = d
	var me: Dictionary = _speed_db.get(hero, {})
	for c in me.get("loops", {}):
		clip_speeds[c] = float(me["loops"][c]["speed_mps"])
	for c in me.get("root_motion", {}):
		clip_turns[c] = float(me["root_motion"][c]["turn_deg"])
	if clip_speeds.is_empty():
		clip_speeds = {"walk": WALK_CLIP_SPEED, "walk_brisk": 1.48, "jog": 3.33, "sprint": 4.13}
	if hero == "jules":
		for c in clip_speeds:
			clip_speeds[c] = float(clip_speeds[c]) * JULES_STRIDE

func has_clip(base: String) -> bool:
	return _ap != null and _ap.has_animation("%s_%s" % [hero, base])

## The loop whose own speed is closest (as a ratio) to the body speed, with 8 % hysteresis
## (Graphy 2's LocoPick). Returns [loop, speed_scale].

## Sprint clip speed_mps is a hair high: at game 5.2 m/s / 4.126 the feet lag ~0.2 m/s (x1.26).
## Treat the clip as 0.16 m/s slower so playback rises (~x1.31) and the stride matches the body.
## looks pass §7: Jules clip speeds x1.03; add the same 0.12 m/s to the fudge so playback stays ~x1.31
## (smoke: ps[1] > 1.28). Other characters keep the original 0.16.
func _loop_clip_speed(clip: String) -> float:
	var v := float(clip_speeds.get(clip, WALK_CLIP_SPEED))
	if clip == "sprint":
		var fudge := 0.16 + ((JULES_STRIDE - 1.0) * 4.13 if hero == "jules" else 0.0)
		v = maxf(0.4, v - fudge)
	return v

func pick_loop(spd: float, hint := "") -> Array:
	if spd < IDLE_BELOW:
		loco = "idle_relaxed"
		return [loco, 1.0]
	# the player's gait decides jog vs sprint (Mara's clips are slower, so a pure ratio pick
	# would make her sprint at jog speed); walks still pick by ratio
	if hint == "sprint" and spd > 3.6 and has_clip("sprint"):
		loco = "sprint"
		return [loco, spd / _loop_clip_speed("sprint")]
	if (hint == "jog" or hint == "sprint") and spd > 2.2 and has_clip("jog"):
		loco = "jog"
		return [loco, spd / _loop_clip_speed("jog")]
	var best := ""
	var best_err := 1e9
	var pool := LOOPS if hint == "" else ["walk", "walk_brisk"]
	for c in pool:
		if not clip_speeds.has(c) or not has_clip(c):
			continue
		var err := absf(log(spd / _loop_clip_speed(c)))
		if c == loco:
			err -= HYST
		if err < best_err:
			best_err = err
			best = c
	if best == "":
		best = "walk"
	loco = best
	return [loco, spd / _loop_clip_speed(loco)]

## Play a one-shot clip once (from..to seconds of the clip, at scale). With root=true its Root-bone
## motion is reported in root_pos / root_yaw; yaw_to_deg rescales the measured turn to the angle wanted
## (turn_r90 only turns 81 degrees: finish it in code).
func one_shot(base: String, scale := 1.0, from := 0.0, to := -1.0, root := false, yaw_to_deg := 0.0, blend := 0.12) -> bool:
	if _ap == null or not has_clip(base) or _far:
		return false
	var nm := "%s_%s" % [hero, base]
	var an := _ap.get_animation(nm)
	if loco_blend and base in TREE_SHOTS and not ("--old-shots" in OS.get_cmdline_user_args()):
		# pass 2: one-shot inside the blend tree, over the phase-locked loops
		var end := an.length if to < 0.0 else minf(to, an.length)
		shot = base
		_shot_tree = true
		_shot_t = 0.0
		_shot_len = maxf(end - from, 0.05)
		_shot_scale = scale
		_shot_root = root
		_shot_hold = false
		_shot_yaw_mul = 1.0
		if yaw_to_deg != 0.0:
			var cy := clip_yaw_deg(base, from, end)
			if absf(cy) > 5.0:
				_shot_yaw_mul = yaw_to_deg / cy
		if _src != "tree":
			loco_blend.fade_from(maxf(blend, 0.08))
			_src = "tree"
		loco_blend.fire(nm, from, end, scale, maxf(blend, 0.06), 0.18)
		_clip = nm
		log_clips.append(base)
		return true
	_shot_tree = false
	shot = base
	_shot_end = (an.length if to < 0.0 else minf(to, an.length)) - (0.04 if an.loop_mode != Animation.LOOP_NONE else 0.0)
	_shot_root = root
	_shot_hold = false
	_shot_yaw_mul = 1.0
	if yaw_to_deg != 0.0 and clip_turns.get(base, 0.0) != 0.0:
		_shot_yaw_mul = yaw_to_deg / float(clip_turns[base])
	_clip = nm
	if _src == "tree":
		_to_ap(blend)
		_ap.play(nm, 0.0)
	else:
		_ap.play(nm, blend)
	_ap.seek(from, true)
	_ap.speed_scale = scale
	log_clips.append(base)
	return true

## Dec 11: switch the body from the LocoBlend tree back to the AnimationPlayer with a short pose fade.
func _to_ap(fade := 0.15) -> void:
	if _src == "tree" and loco_blend:
		loco_blend.fade_from(maxf(fade, 0.08))
	_src = "ap"

func stop_shot() -> void:
	if _shot_tree and loco_blend:
		loco_blend.shot_out()
	_shot_tree = false
	shot = ""
	_shot_hold = false

func hold_shot() -> void:
	_shot_hold = true

func _shot_tick(delta: float) -> void:
	if _shot_hold:
		_ap.advance(0.0)
		return
	_ap.advance(delta)
	if shot == "zeus_hold":
		if gesture_name == "":
			shot = ""
		return
	if _shot_root:
		root_pos = _ap.get_root_motion_position()
		root_yaw = _ap.get_root_motion_rotation().get_euler().z * _shot_yaw_mul
	if _ap.current_animation_position >= _shot_end - 0.001 or not _ap.is_playing():
		if shot == "zeus_raise" and gesture_name != "":
			one_shot("zeus_hold", 1.0)
			return
		shot = ""

## Finger-only grip overlays (grip_r: Zeus bolt / knight sword, grip_l: shield).
func _cache_grips() -> void:
	for side in ["r", "l"]:
		var nm := "%s_grip_%s" % [hero, side]
		if not _ap.has_animation(nm):
			continue
		var an := _ap.get_animation(nm)
		for t in an.get_track_count():
			if an.track_get_type(t) != Animation.TYPE_ROTATION_3D or an.track_get_key_count(t) == 0:
				continue
			var bone := String(an.track_get_path(t)).get_slice(":", 1)
			var finger := bone.begins_with("thumb") or bone.begins_with("index") or bone.begins_with("middle") or bone.begins_with("ring") or bone.begins_with("pinky")
			if finger and bone.ends_with("_" + side):
				var id := _skel.find_bone(bone)
				if id >= 0:
					_grip_pose[side][id] = an.track_get_key_value(t, an.track_get_key_count(t) - 1)

func set_costume_grips(k: String) -> void:
	costume = k
	grip_r = k == "zeus" or k == "knight"
	grip_l = k == "knight"

func _apply_grips() -> void:
	for side in ["r", "l"]:
		if (side == "r" and grip_r) or (side == "l" and grip_l):
			var pose: Dictionary = _grip_pose[side]
			for id in pose:
				_skel.set_bone_pose_rotation(id, pose[id])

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
	root_pos = Vector3.ZERO
	root_yaw = 0.0
	if sitting:
		stop_shot()
		_to_ap(0.25)
		_play("%s_idle_relaxed" % hero)
		_ap.speed_scale = 0.5
		_ap.advance(delta)
	elif shot != "" and _shot_tree:
		# pass 2: the tree plays the one-shot over the loops (loops keep phase + speed underneath)
		loco_blend.tick(delta, speed, gait_hint)
		_shot_t += delta * _shot_scale
		if _shot_root:
			root_pos = loco_blend.tree.get_root_motion_position()
			root_yaw = loco_blend.tree.get_root_motion_rotation().get_euler().z * _shot_yaw_mul
		if _shot_t >= _shot_len - 0.001 and not _shot_hold:
			loco_blend.shot_out()
			_shot_tree = false
			shot = ""
	elif shot != "":
		_shot_tick(delta)
	else:
		var pk := pick_loop(speed, gait_hint)
		var base: String = pk[0]
		var scale: float = pk[1]
		if base == "idle_relaxed":
			_idle_t += delta
			if talking and has_clip("talk_explain"):
				base = "talk_angry" if mood < -0.4 and has_clip("talk_angry") else "talk_explain"
				_idle_t = 0.0
			elif _idle_t > _fidget_at and has_clip("fidget_yawn") and gesture_name == "":
				_idle_t = 0.0
				_fidget_at = _rng.randf_range(8.0, 15.0)
				one_shot("fidget_yawn", 1.0, 0.0, -1.0, false, 0.0, 0.3)
		else:
			_idle_t = 0.0
		if shot == "" and loco_blend and (base in LOOPS or base == "idle_relaxed"):
			# Dec 11: stride-matched blend of every loop at once (phase-locked), no per-band cross-fades
			if base != loco_last and base in LOOPS:
				log_clips.append(base)
			loco_last = base
			if _src != "tree":
				loco_blend.fade_from(0.2)
				_src = "tree"
			_clip = "<loco_tree>"
			loco_blend.tick(delta, speed, gait_hint)
		elif shot == "":
			if not ("%s_%s" % [hero, base]) in [_clip] and base in LOOPS:
				log_clips.append(base)
			if _src == "tree":
				_to_ap(0.2)
				_ap.play("%s_%s" % [hero, base], 0.0)
				_clip = "%s_%s" % [hero, base]
			_play("%s_%s" % [hero, base])
			_ap.speed_scale = clampf(scale, 0.5, 1.6) if base in LOOPS else 1.0
			_ap.advance(delta)
		else:
			_shot_tick(delta)
	if loco_blend:
		loco_blend.apply_fade(delta)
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
	_apply_grips()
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
		"Victory Pose" when shot.begins_with("zeus"):
			pass
		"Heroic Salute" when shot.begins_with("zeus"):
			pass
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
	if skate_clips and skate_clips.is_playing():
		# Dec 9: a baked trick clip owns the base pose; the overlays below still apply on top
		_clip = skate_clips.anim_name()
		skate_clips.tick(delta)
	else:
		_src = "ap"      # board mount: the skate clip takes over directly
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

## Dec 9 skate hooks: start a baked trick clip (ollie, land, manual, grind_50, ...). Returns false (and changes
## nothing) when no clip of that name is baked yet, so skate_pose() keeps its procedural pose.
func play_trick(name: String, params := {}) -> bool:
	if skate_clips == null or _far:
		return false
	return skate_clips.play_trick(name, params)

func clear_skate_pose() -> void:
	_skating = false
	if skate_clips:
		skate_clips.stop()
	_pivot.rotation.y = 0.0
	_pivot.position.y = 0.0
	if _twin:
		_twin.clear_skate_pose()

func play_gesture(n: String) -> void:
	super.play_gesture(n)
	if _twin:
		_twin.play_gesture(n)
	# v10: real body clips for some wheel gestures
	if n == "Point & Laugh" and has_clip("laugh"):
		one_shot("laugh", 1.1, 0.4, 0.4 + GESTURE_TIME * 1.1, false, 0.0, 0.2)
	elif (n == "Victory Pose" or n == "Heroic Salute") and costume == "zeus" and has_clip("zeus_raise"):
		one_shot("zeus_raise", 1.0, 0.0, -1.0, false, 0.0, 0.1)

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

# ------------------------------------------------------------------ v11: meters on the body
func _build_wear() -> void:
	meter_pose = MeterPose.new()
	meter_pose.name = "MeterPose"
	_skel.add_child(meter_pose)     # runs after the AnimationPlayer pose and the code poses above
	_zip = _glb.find_child("Jules_ZipPull_Coral", true, false) as Node3D
	if _zip:
		_zip_base = _zip.transform
	# strap toggle: a small gold bead #FFCC40 on the left backpack strap (bead_strap_l, Kind +3)
	var strap := _glb.find_child("Jules_Strap_L", true, false) as MeshInstance3D
	var spine: int = _skel.find_bone("spine_03")
	if strap and spine >= 0:
		var ba := BoneAttachment3D.new()
		ba.bone_name = "spine_03"
		_skel.add_child(ba)
		var aabb := strap.get_aabb()
		var front := Vector3(aabb.get_center().x, aabb.position.y + aabb.size.y * 0.62, aabb.end.z)
		if strap.get_parent() == _skel:
			front = strap.transform * front
		var sg := _skel.get_bone_global_rest(spine)
		_bead = MeshInstance3D.new()
		_bead.name = "bead_strap_l"
		var sm := SphereMesh.new()
		sm.radius = 0.011
		sm.height = 0.022
		_bead.mesh = HeroModel.array_mesh(sm)     # JulesFace walks the glb's meshes: give it an ArrayMesh
		var bm := StandardMaterial3D.new()
		bm.albedo_color = Color("#FFCC40")
		bm.metallic = 0.85
		bm.roughness = 0.3
		_bead.material_override = bm
		_bead.position = sg.affine_inverse() * front + sg.basis.inverse() * Vector3(0, 0, 0.012)
		_bead.visible = false
		ba.add_child(_bead)

## Set from the save each frame (cheap: only changes nodes when a step changes).
func set_meters(kc: int, rr: int) -> void:
	if meter_pose == null:
		return
	meter_pose.kind_cold = kc
	meter_pose.rule_rebel = rr
	if kc == int(wear["kind_cold"]) and rr == int(wear["rule_rebel"]):
		return
	wear["kind_cold"] = kc
	wear["rule_rebel"] = rr
	# zip toggle: one "tooth" per Kind step lower (pull more visible), per Cold step higher;
	# Rebel +3 = backpack half-unzipped, coral pull dangling. Rule-keeper +3 = fully zipped.
	wear["zip_step"] = -kc if rr > -3 else 0
	wear["pack_half_open"] = rr >= 3
	wear["bead_strap_l"] = kc >= 3
	if _zip:
		var t := _zip_base
		t.origin += Vector3(0, 0.012 * float(wear["zip_step"]), 0)
		if wear["pack_half_open"]:
			t.origin += Vector3(0, -0.035, 0.008)
			t.basis = Basis(Vector3.RIGHT, 0.45) * t.basis
		_zip.transform = t
	if _bead:
		_bead.visible = wear["bead_strap_l"]

static func array_mesh(pm: PrimitiveMesh) -> ArrayMesh:
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, pm.get_mesh_arrays())
	return am

## pass 2: how far (degrees, about the Root bone's local Z like get_root_motion_rotation) a clip turns between two times
func clip_yaw_deg(base: String, from: float, to: float) -> float:
	var an := _ap.get_animation("%s_%s" % [hero, base])
	if an == null:
		return 0.0
	for t in an.get_track_count():
		if an.track_get_type(t) == Animation.TYPE_ROTATION_3D and String(an.track_get_path(t)).ends_with(":Root"):
			var a := an.rotation_track_interpolate(t, from)
			var b := an.rotation_track_interpolate(t, to)
			return rad_to_deg((a.inverse() * b).get_euler().z)
	return float(clip_turns.get(base, 0.0))
