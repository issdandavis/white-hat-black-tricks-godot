class_name LocoBlend
extends RefCounted
## Dec 11 movement pass (Graphy 2): stride-matched, phase-synced locomotion blend for HeroModel.
## An AnimationTree (manual process) holds idle + walk + walk_brisk + jog + sprint in a BlendSpace1D keyed by
## ground speed (m/s). Every loop is stretched to a 1-second custom timeline and started at its own LEFT-heel-strike
## (start_offset, measured from the clip), so blended clips share one gait phase. A TimeScale then plays that phase at
## cycles/s = speed / stride(blended), so the planted foot moves at the body's speed: no sliding, no foot shuffle at
## band changes, no cross-fade "double step". One-shots (starts, stops, turns, jumps) stay on the AnimationPlayer;
## HeroModel cross-fades between the two with a short pose fade (fade_from / apply_fade).
const LOOP_ORDER := ["walk", "walk_brisk", "jog", "sprint"]
const MIN_RATE := 0.25          # cycles/s floor while moving very slowly (keeps tiny shuffles alive)

var tree: AnimationTree
var hero := ""
var points := []                # [{clip, speed, stride}] in speed order (idle first, speed 0)
var phase := {}                 # clip -> heel-strike time (s, clip time)
var rate := 1.0                 # last cycles/s
var blend_pos := 0.0
var shot_anim: AnimationNodeAnimation
var act: AnimationNodeOneShot
var shot_clip := ""
var _skel: Skeleton3D
var _fade_pose := []            # [Vector3 pos, Quaternion rot] per bone
var _fade_t := 0.0
var _fade_len := 0.0
static var _phase_cache := {}

## build on the glb's AnimationPlayer. clip_speeds: loop -> m/s at speed_scale 1 (HeroModel.clip_speeds).
func setup(ap: AnimationPlayer, skel: Skeleton3D, hero_name: String, clip_speeds: Dictionary, root_track: NodePath) -> bool:
	hero = hero_name
	_skel = skel
	var idle := "%s_idle_relaxed" % hero
	if not ap.has_animation(idle):
		idle = "%s_idle" % hero
	if not ap.has_animation(idle):
		return false
	points = [{"clip": idle, "speed": 0.0, "stride": 1.0}]
	for c in LOOP_ORDER:
		var nm := "%s_%s" % [hero, c]
		if ap.has_animation(nm) and clip_speeds.has(c):
			var cyc := ap.get_animation(nm).length
			points.append({"clip": nm, "speed": float(clip_speeds[c]), "stride": float(clip_speeds[c]) * cyc, "cycle": cyc})
	if points.size() < 2:
		return false
	_measure_phases(ap)
	for p in points:
		var mv := float(phase.get("_v:" + str(p["clip"]), 0.0))
		if p["speed"] > 0.0 and mv > 0.3 and absf(log(mv / float(p["speed"]))) < 0.5:   # trust the feet within x1.65
			p["speed"] = mv
			p["stride"] = mv * float(p["cycle"])
	points.sort_custom(func(a, b): return float(a["speed"]) < float(b["speed"]))
	if OS.get_environment("LOCO_DBG") != "": print("LOCO_POINTS ", hero, " ", points, " ", phase)
	var bs := AnimationNodeBlendSpace1D.new()
	bs.sync = true                          # keep all loops advancing so their phases stay locked
	bs.min_space = 0.0
	bs.max_space = float(points[-1]["speed"]) + 0.01
	for p in points:
		var an := AnimationNodeAnimation.new()
		an.animation = p["clip"]
		an.use_custom_timeline = true
		an.timeline_length = 1.0
		an.stretch_time_scale = true
		an.loop_mode = Animation.LOOP_LINEAR
		an.start_offset = float(phase.get(p["clip"], 0.0))
		bs.add_blend_point(an, float(p["speed"]), -1, StringName(str(p["clip"])))
	var bt := AnimationNodeBlendTree.new()
	bt.add_node("loco", bs, Vector2(0, 0))
	var ts := AnimationNodeTimeScale.new()
	bt.add_node("rate", ts, Vector2(200, 0))
	bt.connect_node("rate", 0, "loco")
	# pass 2: starts / stops / turns / reversal plants are one-shots INSIDE the tree, layered over the running
	# loop blend (the loops keep their phase underneath, so a start lands on the right foot of the walk)
	shot_anim = AnimationNodeAnimation.new()
	shot_anim.use_custom_timeline = true
	shot_anim.stretch_time_scale = false
	shot_anim.loop_mode = Animation.LOOP_NONE
	bt.add_node("shot", shot_anim, Vector2(0, 200))
	var srate := AnimationNodeTimeScale.new()
	bt.add_node("srate", srate, Vector2(200, 200))
	bt.connect_node("srate", 0, "shot")
	act = AnimationNodeOneShot.new()
	act.fadein_time = 0.12
	act.fadeout_time = 0.18
	act.mix_mode = AnimationNodeOneShot.MIX_MODE_BLEND
	bt.add_node("act", act, Vector2(400, 0))
	bt.connect_node("act", 0, "rate")
	bt.connect_node("act", 1, "srate")
	bt.connect_node("output", 0, "act")
	tree = AnimationTree.new()
	tree.name = "LocoTree"
	tree.tree_root = bt
	tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	ap.get_parent().add_child(tree)
	tree.root_node = tree.get_path_to(ap.get_node(ap.root_node))
	tree.anim_player = tree.get_path_to(ap)
	tree.root_motion_track = root_track     # in-place: the loops' Root travel is pulled out like the player's
	tree.active = true
	return true

## LEFT heel strike = the frame where the left foot is furthest ahead of the right (skeleton +Z is forward).
func _measure_phases(ap: AnimationPlayer) -> void:
	if _phase_cache.has(hero):
		phase = _phase_cache[hero]
		return
	var fl := _skel.find_bone("foot_l")
	var fr := _skel.find_bone("foot_r")
	var bal := _skel.find_bone("ball_l")
	var bar := _skel.find_bone("ball_r")
	for p in points:
		var nm: String = p["clip"]
		if p["speed"] == 0.0 or fl < 0 or fr < 0:
			phase[nm] = 0.0
			continue
		var an := ap.get_animation(nm)
		var best := -1e9
		var best_t := 0.0
		var n := 96
		var balls := []
		# poses are evaluated straight from the clip's tracks (seek() does not pose the skeleton while
		# the player is still being built inside _ready, which silently zeroed every phase before)
		var tr := _track_map(an)
		for i in n:
			var t := an.length * float(i) / float(n)
			var d := _bone_pos(an, tr, fl, t).z - _bone_pos(an, tr, fr, t).z
			if d > best:
				best = d
				best_t = t
			balls.append([_bone_pos(an, tr, bal if bal >= 0 else fl, t), _bone_pos(an, tr, bar if bar >= 0 else fr, t)])
		phase[nm] = best_t
		# measured stride speed: how fast the PLANTED (lower) foot travels backward at speed_scale 1.
		# The clips' authored speed_mps is off for running gaits (jog: 3.43 authored vs 2.83 at the feet), which is
		# what made the old jog/sprint slide; the blend uses what the feet actually do.
		var vs := []
		var lo := [1e9, 1e9]
		for e in balls:
			lo[0] = minf(lo[0], e[0].y)
			lo[1] = minf(lo[1], e[1].y)
		for i in n:
			var a: Array = balls[i]
			var b: Array = balls[(i + 1) % n]
			var k := 0 if a[0].y < a[1].y else 1
			# only true ground contact: within 1.5 cm of that foot's lowest point (running gaits have a flight
			# phase where the "lower" foot is mid-swing)
			if a[k].y < lo[k] + 0.015 and b[k].y < lo[k] + 0.015:
				vs.append(-(b[k].z - a[k].z) / (an.length / float(n)))
		vs.sort()
		phase["_v:" + nm] = vs[vs.size() / 2] if vs.size() > 4 else 0.0
	_phase_cache[hero] = phase

## bone name -> [pos track, rot track, scale track] (-1 = none) for one clip
func _track_map(an: Animation) -> Dictionary:
	var m := {}
	for i in an.get_track_count():
		var bn := String(an.track_get_path(i).get_concatenated_subnames())
		if bn == "":
			continue
		var e: Array = m.get(bn, [-1, -1, -1])
		match an.track_get_type(i):
			Animation.TYPE_POSITION_3D: e[0] = i
			Animation.TYPE_ROTATION_3D: e[1] = i
			Animation.TYPE_SCALE_3D: e[2] = i
		m[bn] = e
	return m

## skeleton-space position of a bone at clip time t. The parentless Root stays at rest (its travel is
## the root motion the mixer pulls out in game).
func _bone_pos(an: Animation, tr: Dictionary, bone: int, t: float) -> Vector3:
	var xf := Transform3D.IDENTITY
	var b := bone
	while b >= 0:
		var rest := _skel.get_bone_rest(b)
		var local := rest
		var par := _skel.get_bone_parent(b)
		var e: Array = tr.get(_skel.get_bone_name(b), [-1, -1, -1])
		if par >= 0:
			var pos := an.position_track_interpolate(e[0], t) if e[0] >= 0 else rest.origin
			var rot := an.rotation_track_interpolate(e[1], t) if e[1] >= 0 else rest.basis.get_rotation_quaternion()
			var scl := an.scale_track_interpolate(e[2], t) if e[2] >= 0 else rest.basis.get_scale()
			local = Transform3D(Basis(rot).scaled(scl), pos)
		xf = local * xf
		b = par
	return xf.origin

## Pose the loops for this frame. speed = ground speed (m/s); gait caps the blend (walk never shows a jog, etc.).
func tick(delta: float, speed: float, gait := "", scale := 1.0) -> void:
	var top := float(points[-1]["speed"])
	var cap := top
	if gait == "walk" or gait == "":
		cap = _speed_of("walk_brisk", _speed_of("walk", top))
	elif gait == "jog":
		cap = _speed_of("jog", top)   # (blending part-way into sprint looked longer-strided but slid 11 %: pure jog matches)
	blend_pos = clampf(speed, 0.0, cap)
	# blended stride per cycle of the two neighbouring points
	var stride := float(points[1]["stride"])
	for i in range(1, points.size()):
		var a: Dictionary = points[i - 1]
		var b: Dictionary = points[i]
		if blend_pos <= float(b["speed"]) or i == points.size() - 1:
			var t := clampf((blend_pos - float(a["speed"])) / maxf(float(b["speed"]) - float(a["speed"]), 0.001), 0.0, 1.0)
			stride = lerpf(float(a["stride"]) if a["speed"] > 0.0 else float(b["stride"]), float(b["stride"]), t)
			break
	if speed < 0.05:
		rate = 1.0 / maxf(_idle_len(), 0.5)     # idle plays at its own speed
	else:
		rate = maxf(speed / maxf(stride, 0.1), MIN_RATE)
	tree.set("parameters/loco/blend_position", blend_pos)
	tree.set("parameters/rate/scale", rate * scale)
	tree.advance(delta)

func _speed_of(base: String, fallback: float) -> float:
	for p in points:
		if p["clip"] == "%s_%s" % [hero, base]:
			return float(p["speed"])
	return fallback

func _idle_len() -> float:
	var ap := tree.get_node(tree.anim_player) as AnimationPlayer
	return ap.get_animation(points[0]["clip"]).length if ap else 1.0

## Snapshot the current skeleton pose and fade from it over `len` seconds (call at a source switch).
func fade_from(len: float) -> void:
	_fade_pose.clear()
	for b in _skel.get_bone_count():
		_fade_pose.append([_skel.get_bone_pose_position(b), _skel.get_bone_pose_rotation(b)])
	_fade_t = 0.0
	_fade_len = maxf(len, 0.0001)

## After the new source has posed the skeleton, blend the snapshot back in (smoothstep).
func apply_fade(delta: float) -> void:
	if _fade_pose.is_empty():
		return
	_fade_t += delta
	var u := clampf(_fade_t / _fade_len, 0.0, 1.0)
	var w := 1.0 - u * u * (3.0 - 2.0 * u)
	if w <= 0.001:
		_fade_pose.clear()
		return
	for b in mini(_skel.get_bone_count(), _fade_pose.size()):
		var pr: Array = _fade_pose[b]
		_skel.set_bone_pose_position(b, _skel.get_bone_pose_position(b).lerp(pr[0], w))
		_skel.set_bone_pose_rotation(b, _skel.get_bone_pose_rotation(b).slerp(pr[1], w))

## pass 2: play clip[from..to] as a one-shot over the loop blend (scale = playback speed). fade_in/out in seconds.
func fire(clip: String, from: float, to: float, scale: float, fade_in := 0.12, fade_out := 0.18) -> void:
	shot_anim.animation = clip
	shot_anim.start_offset = from
	shot_anim.timeline_length = maxf(to - from, 0.05)
	act.fadein_time = fade_in
	act.fadeout_time = fade_out
	tree.set("parameters/srate/scale", scale)
	tree.set("parameters/act/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
	shot_clip = clip

func shot_out() -> void:
	if shot_clip != "":
		tree.set("parameters/act/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
	shot_clip = ""

func shot_active() -> bool:
	return bool(tree.get("parameters/act/active"))
