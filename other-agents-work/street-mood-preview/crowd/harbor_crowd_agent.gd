class_name HarborCrowdAgent
extends Node3D
## One Harbor End pedestrian (Tier 0 near / Tier 1 mid). Lives in "lane space": x across the
## street, z along it, in the crowd frame (the tilted -4 degree street node), so walking downhill
## is just z decreasing and the body is always grounded on the sidewalk plane. The visual body is
## kept upright in world space (people stand vertical on a slope, they don't lean with it).
## Steering: lane spring + separation + keep-right head-on dodge + overtake + player parting +
## pole obstacles. No per-frame NavMesh queries (AC Unity's bulks also just follow
## predefined paths and resolve contacts by nudging position).
## Graphy 2 · White Hat, Black Tricks · Dec 2026 · original code.

enum State { WALKING, GOING_TO_SPOT, WINDOW_SHOP, CHAT_PAIR, LEAN_CURB, AWNING_SHELTER, PHONE_PAUSE }
const STATE_NAMES := ["WALKING", "GOING_TO_SPOT", "WINDOW_SHOP", "CHAT_PAIR", "LEAN_CURB", "AWNING_SHELTER", "PHONE_PAUSE"]
const AVOID_R := 1.5
const PLAYER_R := 1.9
const BUMP_R := 0.62
const LOOK_BONES := {"spine_03": 0.3, "neck_01": 0.2, "head": 0.5}

var manager: Node
var body_id := ""
var look_name := ""
var model: Node3D
var ap: AnimationPlayer
var skel: Skeleton3D
var clip_speed := {"walk": 0.85, "walk_brisk": 1.48}
var clips := {}                  # base name -> full clip name
var top_tint := Color.GRAY
var bottom_tint := Color.DIM_GRAY

# lane-space state
var p := Vector2.ZERO            # (x, z) in the crowd frame
var vel := Vector2.ZERO
var desired_vel := Vector2.ZERO
var heading := 0.0               # yaw in the crowd frame, atan2(dx, dz); model faces +Z
var side := 1                    # +1 near (rockery) sidewalk, -1 far (storefront) sidewalk
var dir := -1                    # -1 downhill (-z), +1 uphill
var lane_x := 0.0
var lane_jitter := 0.0
var pref_speed := 1.25
var height_scale := 1.0
var state: int = State.WALKING
var tier := -1
var steer_accum := 0.0
var anim_accum := 0.0

# smart objects
var spot: Node = null            # CrowdLifeSpot
var slot := -1
var slot_p := Vector2.ZERO
var slot_yaw := 0.0
var dwell := 0.0
var think_t := 0.0

# walking pairs (AC Unity: NPCs who know each other walk / stop together)
var buddy: HarborCrowdAgent = null      # set on the follower: its leader
var follower: HarborCrowdAgent = null   # set on the leader
var buddy_offset := 0.0

# look / cycle breakers (AC2 "look axis" + "cycle breaker")
var look_target := Vector3.ZERO
var has_look := false
var look_yaw := 0.0
var look_pitch := 0.0
var want_pitch := 0.0
var glance_t := 0.0
var glance_left := 0.0
var talk_t := 0.0
var cur_clip := ""
var idle_clip := "idle"
var bump_cool := 0.0
var bumps := 0
var rng := RandomNumberGenerator.new()
var _bone_ids := {}

func setup(mgr: Node, scene: PackedScene, id: String, look: Dictionary, seed_value: int, speeds: Dictionary) -> void:
	manager = mgr
	body_id = id
	rng.seed = seed_value
	look_name = look.get("name", "")
	top_tint = look.get("top", Color.GRAY)
	bottom_tint = look.get("bottom", Color.DIM_GRAY)
	clip_speed = speeds.duplicate()
	model = scene.instantiate() as Node3D
	model.name = "Body"
	add_child(model)
	ap = model.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	skel = model.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	for a in ap.get_animation_list():
		var base := String(a).trim_prefix(id + "_")
		clips[base] = String(a)
		var an := ap.get_animation(a)
		an.loop_mode = Animation.LOOP_LINEAR
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	# Root-bone travel is pulled out by the mixer (we move the body ourselves) so the mesh never
	# drifts off the agent and snaps back at the loop point.
	ap.root_motion_track = NodePath(String(ap.get_node(ap.root_node).get_path_to(skel)) + ":Root")
	for b in LOOK_BONES:
		_bone_ids[b] = skel.find_bone(b)
	# Draw-call diet: tiny parts (lashes, brow strands, laces, buttons, watch, eyes) fade out past
	# detail_range and never cast shadows. ~40 % of a body's surfaces are this small.
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		_meshes.append(m)
		if m.get_aabb().get_longest_axis_size() < 0.16:
			m.visibility_range_end = manager.detail_range
			m.visibility_range_end_margin = 2.0
			m.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_detail_meshes += 1
	height_scale = rng.randf_range(0.95, 1.05)
	idle_clip = "idle_relaxed" if rng.randf() < 0.5 and clips.has("idle_relaxed") else "idle"
	_dress(look)
	glance_t = rng.randf_range(2.0, 7.0)

func has_clip(base: String) -> bool:
	return clips.has(base)

## Clothing tint + prop toggles (palette swap / accessory variety on one shared rig).
func _dress(look: Dictionary) -> void:
	var hide_cap := not bool(look.get("cap", false))
	var hide_bag := not bool(look.get("bag", false))
	var hide_apron := not bool(look.get("apron", false))
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var n := String(m.name).to_lower()
		if hide_cap and n.contains("cap") and not n.contains("capsule"):
			m.visible = false
			continue
		if hide_bag and (n.contains("backpack") or n.contains("strap_")):
			m.visible = false
			continue
		if hide_apron and n.contains("apron"):
			m.visible = false
			continue
		var tint := Color(0, 0, 0, 0)
		if n.ends_with("_hoodie") or n.ends_with("_top") or n.ends_with("_hoodroll"):
			tint = top_tint
		elif n.ends_with("_jeans") or n.ends_with("_pants"):
			tint = bottom_tint
		elif n.ends_with("_vest") or n.ends_with("_apron") or n.ends_with("_cap"):
			tint = look.get("accent", top_tint.darkened(0.3))
		if tint.a <= 0.0:
			continue
		for s in m.mesh.get_surface_count():
			var base_mat := m.get_active_material(s)
			if base_mat is StandardMaterial3D:
				m.set_surface_override_material(s, manager.cloth_material(base_mat, tint))

## --- per-tick API driven by HarborCrowdManager --------------------------------------------

func is_moving_state() -> bool:
	return state == State.WALKING or state == State.GOING_TO_SPOT

func state_name() -> String:
	return STATE_NAMES[state]

func think(dt: float) -> void:
	if bump_cool > 0.0:
		bump_cool -= dt
	if state >= State.WINDOW_SHOP:
		if buddy == null:
			dwell -= dt
			if dwell <= 0.0:
				leave_spot()
				return
			# CHAT_PAIR: if the partner walked off, don't talk to thin air for long
			if state == State.CHAT_PAIR and spot != null and spot.partner_of(self) == null and dwell > 2.5:
				dwell = rng.randf_range(0.8, 2.5)
		return
	if state != State.WALKING or buddy != null or tier >= 2:
		return
	think_t -= dt
	if think_t > 0.0:
		return
	think_t = rng.randf_range(1.5, 3.5)
	if rng.randf() < manager.spot_interest:
		var s: Node = manager.find_spot(self)
		if s != null:
			go_to_spot(s)

func go_to_spot(s: Node, want_slot := -1) -> bool:
	var k: int = s.claim(self, want_slot)
	if k < 0:
		return false
	spot = s
	slot = k
	var st: Array = manager.slot_frame(s, k)
	slot_p = st[0]
	slot_yaw = st[1]
	state = State.GOING_TO_SPOT
	dwell = rng.randf_range(s.dwell_min, s.dwell_max)
	if follower != null and s.spot_type == 1 and s.free_slots() > 0:   # CHAT_PAIR: the buddy comes too
		follower.go_to_spot(s, 1 - k)
	return true

func arrive_at_spot() -> void:
	state = State.WINDOW_SHOP + int(spot.spot_type)
	vel = Vector2.ZERO
	talk_t = 0.0

func leave_spot() -> void:
	if spot != null:
		spot.release(self)
	spot = null
	slot = -1
	state = State.WALKING
	if rng.randf() < 0.35:
		dir = -dir
	lane_x = manager.lane_for(side, dir)
	if follower != null and follower.spot != null:
		follower.spot.release(follower)
		follower.spot = null
		follower.slot = -1
		follower.state = State.WALKING
		follower.dir = dir

## Seed directly into a spot (spawn-time set dressing).
func place_in_spot(s: Node, want_slot: int) -> bool:
	if not go_to_spot(s, want_slot):
		return false
	p = slot_p
	heading = slot_yaw
	arrive_at_spot()
	dwell = rng.randf_range(s.dwell_min, s.dwell_max)
	return true

func steer(dt: float, nbrs: Array, has_player: bool, player_p: Vector2, obstacles: PackedVector3Array) -> void:
	var desired := Vector2.ZERO
	var keep_right := -float(dir)
	match state:
		State.WALKING:
			if buddy != null:
				var lead := buddy
				dir = lead.dir
				side = lead.side
				var tx := lead.p.x + buddy_offset
				desired.y = lead.vel.y + clampf(lead.p.y - p.y, -1.0, 1.0) * 0.9
				desired.x = clampf((tx - p.x) * 1.4, -0.7, 0.7)
			else:
				desired.y = dir * pref_speed
				desired.x = clampf((lane_x + lane_jitter - p.x) * 1.1, -0.55, 0.55)
		State.GOING_TO_SPOT:
			var to := slot_p - p
			var d := to.length()
			if d < 0.14:
				p = p.lerp(slot_p, 0.5)
				arrive_at_spot()
				desired_vel = Vector2.ZERO
				return
			desired = to / d * minf(pref_speed, d * 1.3 + 0.2)
		_:
			desired = (slot_p - p) * 2.0
			desired_vel = desired.limit_length(0.3)
			return
	var sep := Vector2.ZERO
	for o in nbrs:
		var a := o as HarborCrowdAgent
		if a == self:
			continue
		var off := p - a.p
		var d := off.length()
		if a == buddy or a == follower:
			if d < 0.62 and d > 0.001:
				sep += off / d * (0.62 - d) * 3.0      # walking pairs: close, but never inside each other
			continue
		if d < 0.001:
			off = Vector2(rng.randf_range(-1, 1), rng.randf_range(-1, 1)) * 0.01
			d = 0.01
		if d < AVOID_R:
			var w := pow(1.0 - d / AVOID_R, 2.0)
			sep += off / d * w * (2.2 if not a.is_moving_state() else 1.5)
		var ahead := (a.p.y - p.y) * dir
		if ahead > 0.0 and ahead < 3.6 and absf(a.p.x - p.x) < 0.85:
			var fall := 1.0 - ahead / 3.6
			if a.vel.y * dir < -0.1:
				sep.x += keep_right * fall * 0.9          # head-on: both step to their right
			elif state == State.WALKING and buddy == null and absf(a.vel.y) < absf(vel.y) - 0.08:
				sep.x -= keep_right * fall * 0.55          # faster walker passes on the left ...
				desired.y *= lerpf(1.0, 0.85, fall)        # ... and eases off instead of jamming
			elif not a.is_moving_state():
				sep.x += (1.0 if p.x >= a.p.x else -1.0) * fall * 0.8
	if has_player:
		var off := p - player_p
		var d := off.length()
		if d < PLAYER_R:
			var w := 1.0 - d / PLAYER_R
			sep += (off / maxf(d, 0.01)) * w * 2.4
			desired *= lerpf(1.0, 0.55, w)
			if d < BUMP_R and bump_cool <= 0.0:       # shoulder bump: stagger + glance at the player
				bumps += 1
				bump_cool = 2.0
				vel *= 0.35
				glance_left = 1.2
	for ob in obstacles:
		var off := p - Vector2(ob.x, ob.y)
		var d := off.length()
		var r := ob.z + 0.45
		if d < r:
			sep += off / maxf(d, 0.01) * (1.0 - d / r) * 2.8
	desired_vel = (desired + sep).limit_length(pref_speed * 1.3)

func integrate(dt: float) -> void:
	vel = vel.lerp(desired_vel, 1.0 - exp(-dt * 4.0))
	p += vel * dt
	var b: Vector2 = manager.walk_bounds(side)
	p.x = clampf(p.x, b.x, b.y)
	if state == State.WALKING and buddy == null:
		var span: Vector2 = manager.rigged_z_span
		if (dir < 0 and p.y < span.x) or (dir > 0 and p.y > span.y):
			var nz := span.y if dir < 0 else span.x
			var dz := nz - p.y
			p.y = nz
			if follower != null:
				follower.p.y += dz
	var target := heading
	if is_moving_state() and vel.length() > 0.12:
		target = atan2(vel.x, vel.y)
	elif not is_moving_state():
		target = slot_yaw
	heading = lerp_angle(heading, target, 1.0 - exp(-dt * (5.0 if is_moving_state() else 3.0)))

func tick_anim(dt: float, full_rate: bool) -> void:
	var clip := idle_clip
	var sc := 1.0
	var spd := vel.length()
	if is_moving_state() and spd > 0.22:
		if spd > 1.12 and clips.has("walk_brisk"):
			clip = "walk_brisk"
		else:
			clip = "walk"
		sc = clampf(spd / float(clip_speed.get(clip, 1.0)), 0.55, 1.6)
	else:
		match state:
			State.CHAT_PAIR:
				talk_t -= dt
				if talk_t <= 0.0:
					talk_t = rng.randf_range(2.5, 5.5)
					var r := rng.randf()
					# talk / listen; the rig's "laugh" clip throws both arms up, too big for street chat
					cur_talk = "talk_explain" if r < 0.5 else ("idle_relaxed" if r < 0.8 else "idle")
					if not clips.has(cur_talk):
						cur_talk = "idle_relaxed" if clips.has("idle_relaxed") else "idle"
				clip = cur_talk
			State.WINDOW_SHOP, State.LEAN_CURB:
				clip = "idle_relaxed" if clips.has("idle_relaxed") else "idle"
				sc = 0.85
			State.AWNING_SHELTER:
				clip = idle_clip
			State.PHONE_PAUSE:
				clip = "idle"
				sc = 0.7
	if clip != cur_clip:
		var first := cur_clip == ""
		cur_clip = clip
		ap.play(clips[clip], 0.0 if first else 0.3)
		if first:
			ap.seek(rng.randf() * ap.current_animation_length, true)   # staggered phase: no lockstep
	ap.speed_scale = sc
	anim_accum += dt
	var step := 0.0 if full_rate else 1.0 / float(manager.tier1_anim_hz)
	if anim_accum >= step:
		ap.advance(anim_accum)
		anim_accum = 0.0
		if full_rate:
			_apply_look(dt)

var cur_talk := "idle"

func _update_look_target(dt: float) -> void:
	has_look = false
	want_pitch = 0.0
	match state:
		State.CHAT_PAIR:
			var pa: Object = spot.partner_of(self) if spot != null else null
			if pa != null:
				look_target = (pa as Node3D).global_position + Vector3.UP * 1.55 * (pa as HarborCrowdAgent).height_scale
				has_look = true
		State.WINDOW_SHOP:
			look_target = manager.frame_to_world(Vector3(slot_p.x, manager.sidewalk_top_y + spot.look_height, slot_p.y) + Vector3(sin(slot_yaw), 0, cos(slot_yaw)) * 1.2 + Vector3(0, 0, sin(Time.get_ticks_msec() * 0.0004 + rng.seed % 7) * 0.8))
			has_look = true
			want_pitch = 0.12
		State.PHONE_PAUSE:
			want_pitch = 0.5
		State.WALKING:
			glance_t -= dt
			if glance_t <= 0.0:
				glance_t = rng.randf_range(4.0, 9.0)
				glance_left = rng.randf_range(1.0, 2.0)
				glance_side = 1.0 if rng.randf() < 0.5 else -1.0
			if glance_left > 0.0:
				glance_left -= dt
				if buddy != null or follower != null:
					var o: HarborCrowdAgent = buddy if buddy != null else follower
					look_target = o.global_position + Vector3.UP * 1.55
				else:
					look_target = global_position + (global_basis.z.normalized() * 3.0 + global_basis.x.normalized() * 2.2 * glance_side) + Vector3.UP * 1.5
				has_look = true

var glance_side := 1.0

func _apply_look(dt: float) -> void:
	_update_look_target(dt)
	var want_yaw := 0.0
	if has_look:
		var to := look_target - global_position
		to.y = 0.0
		var fwd := global_basis.z
		fwd.y = 0.0
		if to.length() > 0.05 and fwd.length() > 0.01:
			want_yaw = clampf(fwd.normalized().signed_angle_to(to.normalized(), Vector3.UP), -1.05, 1.05)
	look_yaw = lerpf(look_yaw, want_yaw, 1.0 - exp(-dt * 4.0))
	look_pitch = lerpf(look_pitch, want_pitch, 1.0 - exp(-dt * 4.0))
	if absf(look_yaw) < 0.005 and absf(look_pitch) < 0.005:
		return
	for b in LOOK_BONES:
		var id: int = _bone_ids[b]
		if id < 0:
			continue
		_rotate_bone_world(id, Vector3.UP, look_yaw * float(LOOK_BONES[b]))
	var hid: int = _bone_ids["head"]
	if hid >= 0 and absf(look_pitch) > 0.005:
		_rotate_bone_world(hid, global_basis.x.normalized(), look_pitch)

func _rotate_bone_world(id: int, axis_world: Vector3, angle: float) -> void:
	var gp := skel.get_bone_global_pose(id)
	var axis_skel := (skel.global_basis.orthonormalized().inverse() * axis_world).normalized()
	var axis_local := (gp.basis.orthonormalized().inverse() * axis_skel).normalized()
	skel.set_bone_pose_rotation(id, skel.get_bone_pose_rotation(id) * Quaternion(axis_local, angle))

var _meshes: Array = []
var _detail_meshes := 0

func set_tier(t: int) -> void:
	if t == tier:
		return
	tier = t
	model.visible = t < 2
	if not manager.tier1_cast_shadows:
		for m in _meshes:
			if m.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or t == 0:
				if m.visibility_range_end == 0.0:
					m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if t == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
