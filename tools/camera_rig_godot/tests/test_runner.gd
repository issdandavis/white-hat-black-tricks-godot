extends Node
## camera_rig headless tests (MIT, original). Run through verify/run_verify.py (scratch project, never the game).
## Args: --vectors=PATH (camera_feel golden vectors), --bindings=PATH (godot_slice bindings JSON from run_verify).
## Prints CAMRIG_RESULT {"checks", "fail_count", "failures", "groups"} and quits 0 (all pass) / 1.

var checks := 0
var failures: Array = []
var groups := {}
var _group := ""
var args := {}

func ok(cond: bool, what: String) -> void:
	checks += 1
	groups[_group] = int(groups.get(_group, 0)) + 1
	if not cond:
		failures.append("[%s] %s" % [_group, what])
		print("FAIL ", _group, ": ", what)

func near(a: float, b: float, tol: float, what: String) -> void:
	ok(absf(a - b) <= tol, "%s (got %.6f want %.6f +-%.6f)" % [what, a, b, tol])

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--") and "=" in a:
			args[a.substr(2, a.find("=") - 2)] = a.substr(a.find("=") + 1)
	Engine.physics_ticks_per_second = 60
	await get_tree().process_frame
	_group = "math_vectors"; t_vectors()
	_group = "math_props"; t_math_props()
	_group = "settings"; t_settings()
	_group = "modes"; t_modes()
	_group = "input"; t_input()
	_group = "transitions"; await t_transitions()
	_group = "collision"; await t_collision()
	_group = "shoulder"; await t_shoulder()
	_group = "aim_hunt"; await t_aim()
	_group = "climb"; await t_climb()
	_group = "framing"; await t_framing()
	_group = "accessibility"; await t_accessibility()
	_group = "body"; await t_body()
	_group = "look_input"; await t_look()
	_group = "recenter"; await t_recenter()
	var res := {"checks": checks, "fail_count": failures.size(), "failures": failures, "groups": groups}
	print("CAMRIG_RESULT ", JSON.stringify(res))
	get_tree().quit(0 if failures.is_empty() else 1)

# ------------------------------------------------------------------ fixtures
var world: Node3D
var walker: CharacterBody3D
var rig: CameraRig

class Walker extends CharacterBody3D:
	var hint := {}
	var body_calls: Array = []
	func get_camera_hint() -> Dictionary:
		return hint
	func set_camera_body_visible(v: bool, fp: bool) -> void:
		body_calls.append([v, fp])

func fresh(opts := {}) -> void:
	if world:
		world.queue_free()
		await get_tree().process_frame
	world = Node3D.new()
	add_child(world)
	var floor_body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(200, 1, 200)
	cs.shape = bs
	floor_body.position = Vector3(0, -0.5, 0)
	floor_body.add_child(cs)
	world.add_child(floor_body)
	walker = Walker.new()
	var wcs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.8
	wcs.shape = cap
	wcs.position.y = 0.9
	walker.add_child(wcs)
	world.add_child(walker)
	walker.global_position = Vector3(0, 0, 0)
	rig = CameraRig.new()
	rig.use_builtin_input = false
	world.add_child(rig)
	rig.attach(walker, {"yaw": float(opts.get("yaw", 0.0)), "pitch": float(opts.get("pitch", -0.2))})
	await frames(2)

func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func wall(pos: Vector3, size: Vector3, layer := 1) -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.collision_layer = layer
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	world.add_child(sb)
	sb.global_position = pos
	return sb

func cam_dist() -> float:
	return rig.camera.global_position.distance_to(rig.global_position)

func t_recenter() -> void:
	# a climb recentre offset must not leak into the next mode / aim (it did once: aim pointed at an NPC)
	await fresh({"yaw": 1.2})
	walker.hint = {"climbing": true, "wall_normal": Vector3(0, 0, -1)}
	await frames(150)
	ok(absf(rig.recenter_offset()) > 0.5, "climb built a recentre offset (%.2f)" % rig.recenter_offset())
	walker.hint = {"climbing": false}
	await frames(3)
	ok(absf(rig.recenter_offset()) < 1e-6, "leaving the wall drops the offset")
	rig.set_aiming(true)
	rig.look_at_point(Vector3(0, 1.4, -26))
	await frames(60)
	var ray := rig.get_aim_ray()
	var to: Vector3 = (Vector3(0, 1.4, -26) - ray["origin"]).normalized()
	ok(to.angle_to(ray["direction"]) < deg_to_rad(0.6), "aim after climbing still hits the point (%.2f deg)" % rad_to_deg(to.angle_to(ray["direction"])))
	rig.set_aiming(false)

	# climb recentre works when the host owns yaw (Option A): the rig reports an offset the host applies
	await fresh({"yaw": 1.2})
	rig.external_look = true
	walker.hint = {"climbing": true, "wall_normal": Vector3(0, 0, -1)}
	for i in 150:
		rig.set_look(1.2, -0.12)            # host keeps its own yaw; the rig adds the recentre offset
		await frames(1)
	near(CamMath.wrap_angle(float(rig.get_state()["view_yaw"]) - PI), 0.0, 0.08, "external_look: view faces the wall")
	# host steers: offset resets, no fight
	walker.hint = {"climbing": true, "wall_normal": Vector3(0, 0, -1)}
	rig.set_look(1.7, -0.12)
	await frames(1)
	ok(absf(rig.recenter_offset()) < 1e-6, "external_look: manual look wins (offset reset)")
	near(CamMath.wrap_angle(float(rig.get_state()["view_yaw"]) - 1.7), 0.0, 0.06, "external_look: view follows the host again")
	walker.hint = {"climbing": false}
	rig.external_look = false
	await frames(3)
	# loco_v2 sprint recentre: only when the stick points roughly camera-forward
	await fresh({"yaw": 1.0})
	walker.hint = {"velocity": Vector3(0, 0, -5.2), "gait": "sprint", "move_input": Vector2(0.9, -0.2), "facing_yaw": 0.0}
	for i in 150:
		await frames(1)
	near(rig.yaw, 1.0, 0.01, "sprint + sideways stick: no recentre (loco_v2 rule)")
	walker.hint = {"velocity": Vector3(0, 0, -5.2), "gait": "sprint", "move_input": Vector2(0.1, -1.0), "facing_yaw": 0.0}
	for i in 200:
		await frames(1)
	near(CamMath.wrap_angle(float(rig.get_state()["view_yaw"])), 0.0, 0.05, "sprint + forward stick: recentres behind the body (%.3f)" % float(rig.get_state()["view_yaw"]))
	walker.hint = {}

# ------------------------------------------------------------------ pure math
func t_vectors() -> void:
	var path: String = args.get("vectors", "res://camera_rig_tests/vectors.json")
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	ok(typeof(v) == TYPE_DICTIONARY and v.get("format") == "camera-feel-vectors/1", "vectors file loads: " + path)
	if typeof(v) != TYPE_DICTIONARY:
		return
	for c in v["damper"]:
		var i: Array = c["in"]
		near(CamMath.damper(i[0], i[1], i[2], i[3]), c["out"], 1e-5, "damper %s" % [i])
	for c in v["spring"]:
		var i: Array = c["in"]
		var r := CamMath.spring(i[0], i[1], i[2], i[3], i[4])
		near(r.x, c["out"][0], 1e-4, "spring x %s" % [i])
		near(r.y, c["out"][1], 1e-3, "spring v %s" % [i])
	for c in v["spring_angle"]:
		var i: Array = c["in"]
		var r := CamMath.spring_angle(i[0], i[1], i[2], i[3], i[4])
		near(r.x, c["out"][0], 1e-4, "spring_angle %s" % [i])
	for c in v["stick_curve"]:
		var i: Array = c["in"]
		var r := CamMath.stick_curve(Vector2(i[0], i[1]), i[2], i[3])
		near(r.x, c["out"][0], 1e-5, "stick x %s" % [i])
		near(r.y, c["out"][1], 1e-5, "stick y %s" % [i])
	for c in v["fov"]:
		var i: Array = c["in"]
		near(CamMath.vfov_from_hfov(i[0], i[1]), c["vfov"], 1e-3, "vfov %s" % [i])
		near(CamMath.hfov_from_vfov(i[0], i[1]), c["hfov"], 1e-3, "hfov %s" % [i])
		near(CamMath.fov_for_magnification(i[0], 2.0), c["mag2"], 1e-3, "mag2 %s" % [i])
		near(CamMath.fov_for_magnification(i[0], 4.0), c["mag4"], 1e-3, "mag4 %s" % [i])
	for c in v["zoom_scale"]:
		near(CamMath.zoom_sensitivity_scale(c["in"][0], c["in"][1]), c["out"], 1e-5, "zoom scale %s" % [c["in"]])
	for c in v["sway"]:
		var i: Array = c["in"]
		var r := CamMath.sway(i[0], i[1], i[2])
		near(r.x, c["out"][0], 1e-6, "sway x %s" % [i])
		near(r.y, c["out"][1], 1e-6, "sway y %s" % [i])
	for c in v["head_bob"]:
		var r := CamMath.head_bob(c["in"][0])
		near(r.x, c["out"][0], 1e-6, "bob x %s" % [c["in"]])
		near(r.y, c["out"][1], 1e-6, "bob y %s" % [c["in"]])
	for c in v["breath"]:
		var st := {}
		var trace: Array = []
		for k in int(c["in"]["steps"]):
			trace.append(snappedf(CamMath.breath_step(st, c["in"]["hold"], c["in"]["heart"], c["in"]["dt"]), 1e-6))
		var same: bool = trace.size() == c["steady_trace"].size()
		for k in trace.size():
			same = same and absf(trace[k] - float(c["steady_trace"][k])) < 1e-6
		ok(same, "breath trace matches python (%d steps)" % trace.size())

func t_math_props() -> void:
	# frame-rate independence of the damping math in GDScript (float32-ish tolerance)
	var a := Vector2(0, 0)
	for i in 60:
		a = CamMath.spring(a.x, a.y, 4.0, 0.15, 1.0 / 60.0)
	var b := Vector2(0, 0)
	for i in 24:
		b = CamMath.spring(b.x, b.y, 4.0, 0.15, 1.0 / 24.0)
	near(a.x, b.x, 1e-6, "spring 60 fps == 24 fps after 1 s")
	var x := Vector2.ZERO
	var mono := true
	var prev := 0.0
	for i in 200:
		x = CamMath.spring(x.x, x.y, 1.0, 0.1, 1.0 / 120.0)
		mono = mono and x.x >= prev - 1e-9 and x.x <= 1.0 + 1e-9
		prev = x.x
	ok(mono, "critically damped: monotonic, no overshoot")
	near(CamMath.damper(0.0, 1.0, 0.2, 0.2), 0.5, 1e-6, "damper halflife")
	near(CamMath.wrap_angle(3.0 * PI), PI, 1e-6, "wrap 3pi")
	ok(CamMath.spring_angle(3.0, 0.0, -3.0, 0.1, 1.0 / 60.0).x > 3.0, "angle spring takes the short way")
	var r := CamMath.accel_ramp(1.0, 0.0, 0.1, 0.9, 0.2, 0.4, 2.0)
	near(r.x, 1.0, 1e-6, "ramp before delay")
	r = CamMath.accel_ramp(1.0, 0.4, 0.2, 0.9, 0.2, 0.4, 2.0)
	near(r.x, 2.0, 1e-6, "ramp full")
	ok(CamMath.accel_ramp(0.3, 5.0, 0.1).y == 0.0, "ramp resets below edge")
	near(CamMath.shoulder_clearance(-0.6, 0.5, 0.2), -0.3, 1e-6, "shoulder clearance keeps sign")
	near(CamMath.shoulder_clearance(0.6, -1.0), 0.6, 1e-6, "shoulder clearance when clear")
	near(CamMath.look_ahead(Vector2(30, 40), 0.25, 1.2).length(), 1.2, 1e-5, "look-ahead clamp")

func t_settings() -> void:
	var s := CamRigSettings.new()
	s.from_dict({"fov": 300.0, "head_bob": -1.0, "shoulder": -5, "mouse_sensitivity": "bad", "nope": 1})
	near(s.fov, CamRigSettings.FOV_MAX, 1e-6, "fov clamped")
	near(s.head_bob, 0.0, 1e-6, "head bob clamped")
	ok(s.shoulder == -1, "shoulder normalised")
	near(s.mouse_sensitivity, 1.0, 1e-6, "bad types ignored")
	s.reduced_motion = true
	s.head_bob = 1.0
	ok(s.effective_head_bob() == 0.0 and s.effective_fov_kick() == 0.0 and not s.effective_recenter() and not s.roll_allowed(),
		"reduced motion kills bob, kick, recentre, roll")
	near(s.effective_sway(), 0.35, 1e-6, "reduced motion sway x0.35")
	var path := "user://camrig_test_settings.json"
	s.fov = 80.0
	ok(s.save(path), "settings save")
	var t := CamRigSettings.new()
	ok(t.load_file(path) and absf(t.fov - 80.0) < 1e-4 and t.reduced_motion and t.shoulder == -1, "settings round trip")
	ok(not t.load_file("user://does_not_exist.json"), "missing file -> false")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))

func t_modes() -> void:
	for m in ["ots", "first_person", "climb", "aim", "framing"]:
		var p := CamRigModes.get_preset(m)
		for k in ["arm", "height", "shoulder", "fov_add", "pitch_min", "pitch_max", "pitch_bias", "lead", "halflife", "follow_hl", "body", "first_person"]:
			ok(p.has(k), "preset %s has %s" % [m, k])
		ok(float(p["pitch_min"]) < float(p["pitch_max"]), "preset %s pitch range" % m)
	ok(CamRigModes.next_pov("ots") == "first_person" and CamRigModes.next_pov("first_person") == "ots", "POV cycle")
	ok(CamRigModes.next_pov("climb") == "ots", "POV from a non-POV mode -> ots")
	ok(float(CamRigModes.get_preset("climb")["arm"]) > float(CamRigModes.get_preset("ots")["arm"]), "climb pulls back")
	ok(float(CamRigModes.get_preset("climb")["pitch_bias"]) > 0.1, "climb frames upward")

func t_input() -> void:
	var game := {}
	if args.has("bindings"):
		var g: Variant = JSON.parse_string(FileAccess.get_file_as_string(args["bindings"]))
		if typeof(g) == TYPE_DICTIONARY:
			game = g
	ok(game.size() > 20, "godot_slice bindings loaded (%d actions)" % game.size())
	var hard := CamRigInput.hard_conflicts(game)
	ok(hard.is_empty(), "no hard conflicts with godot_slice: %s" % [hard])
	var all := CamRigInput.find_conflicts(game)
	var ids := all.map(func(c): return "%s/%s" % [c["action"], c["other"]])
	ok("cam_breath/run" in ids, "breath shares Shift with run (context-ok, aim only)")
	ok(not ("cam_pov_cycle/route_view" in ids), "POV key is not V (route_view)")
	ok(game.get("route_view", []).any(func(s): return s.get("key", "") == "V"), "V really is route_view in godot_slice")
	var bad := CamRigInput.find_conflicts({"x": [{"key": "Y"}]})
	ok(bad.size() == 1 and not bad[0]["context_ok"], "checker catches a clash")
	var added := CamRigInput.register()
	ok(added.size() == 4 and InputMap.has_action("cam_pov_cycle"), "register adds 4 actions")
	ok(CamRigInput.register().is_empty(), "register never overwrites existing actions")
	ok(InputMap.action_get_events("cam_aim").size() == 2, "aim has mouse + trigger")

# ------------------------------------------------------------------ rig behaviour
func t_transitions() -> void:
	await fresh()
	near(float(rig.cur["arm"]), 3.8, 0.05, "starts at OTS idle arm (loco_v2 3.8 m)")
	var seen := []
	rig.mode_changed.connect(func(a, b): seen.append([a, b]))
	var done := []
	rig.transition_finished.connect(func(m): done.append(m))
	rig.cycle_pov()
	ok(rig.get_mode() == "first_person" and seen == [["ots", "first_person"]], "cycle_pov -> first person + signal")
	var arm_trace: Array = []
	for i in 100:
		await frames(1)
		arm_trace.append(float(rig.cur["arm"]))
	near(float(rig.cur["arm"]), 0.0, 0.02, "arm collapses to 0 in first person")
	near(rig.camera.fov, rig.settings.fov_first_person, 0.5, "fov eases to first-person fov")
	var mono := true
	for i in range(1, arm_trace.size()):
		mono = mono and arm_trace[i] <= arm_trace[i - 1] + 1e-4 and arm_trace[i] >= -1e-4
	ok(mono, "OTS -> FP arm: monotonic, no overshoot")
	var max_step := 0.0
	for i in range(1, arm_trace.size()):
		max_step = maxf(max_step, absf(arm_trace[i] - arm_trace[i - 1]))
	ok(max_step < 0.6, "no pop: biggest per-frame arm change %.3f m" % max_step)
	ok(done.has("first_person"), "transition_finished(first_person)")
	ok(rig.camera.global_position.distance_to(walker.global_position + Vector3.UP * 1.64) < 0.2, "camera at eye height")
	# interrupt a transition halfway: back to OTS before FP finished -> still smooth, ends at OTS
	rig.cycle_pov()
	await frames(5)
	rig.cycle_pov()
	await frames(3)
	rig.cycle_pov()
	var prev := float(rig.cur["arm"])
	var jumps := 0
	for i in 90:
		await frames(1)
		if absf(float(rig.cur["arm"]) - prev) > 0.6:
			jumps += 1
		prev = float(rig.cur["arm"])
	ok(jumps == 0 and rig.get_mode() == "ots", "mid-transition reversals stay smooth")
	near(float(rig.cur["arm"]), 3.8, 0.05, "back at OTS arm")
	# gait-driven OTS arm (v10 §8) + sprint FOV kick
	walker.hint = {"velocity": Vector3(0, 0, -5.2), "gait": "sprint"}
	await frames(90)
	near(float(rig.cur["arm"]), 4.5, 0.1, "sprint arm 4.5 (loco_v2)")
	ok(rig.camera.fov > rig.settings.fov + 4.0, "sprint FOV kick (%.1f)" % rig.camera.fov)
	# walk -> sprint FOV kick is continuous (no step at the jog threshold)
	walker.hint = {"velocity": Vector3(0, 0, -3.3), "gait": "jog"}
	await frames(90)
	var jog_fov := rig.camera.fov
	ok(jog_fov > rig.settings.fov + 2.0 and jog_fov < rig.settings.fov + 5.0, "jog gets a partial kick (%.1f)" % jog_fov)
	# alert hint (prefect nearby): pull back + widen; off with reduced motion
	walker.hint = {"alert": 1.0}
	await frames(120)
	near(float(rig.cur["arm"]), 3.8 + 0.6, 0.06, "alert pulls the arm back 0.6 m")
	rig.settings.reduced_motion = true
	await frames(120)
	near(float(rig.cur["arm"]), 3.8, 0.06, "reduced motion: no alert pull-back")
	rig.settings.reduced_motion = false
	walker.hint = {}
	ok(not rig.set_mode("aim") and rig.get_mode() == "ots", "set_mode('aim') refused (aim is set_aiming)")
	ok(not rig.set_mode("framing") and rig.get_mode() == "ots", "set_mode('framing') refused without a frame_* call")
	ok(not rig.set_mode("bogus"), "unknown mode refused")

func t_collision() -> void:
	await fresh({"yaw": 0.0, "pitch": 0.0})
	# camera sits at +Z behind the walker; drop a wall between them at z = 2
	var w := wall(Vector3(0, 1.5, 2.0), Vector3(6, 4, 0.3))
	await frames(4)
	ok(rig.get_state()["occluded"], "occlusion detected")
	ok(rig.camera.global_position.z < 2.0 - 0.15 + 0.01, "camera stays in front of the wall (z %.2f)" % rig.camera.global_position.z)
	ok(cam_dist() < 2.0, "arm pulled in (%.2f m)" % cam_dist())
	w.queue_free()
	await frames(1)
	var trace: Array = []
	for i in 80:
		await frames(1)
		trace.append(cam_dist())
	var mono := true
	var max_step := 0.0
	for i in range(1, trace.size()):
		mono = mono and trace[i] >= trace[i - 1] - 1e-3
		max_step = maxf(max_step, trace[i] - trace[i - 1])
	ok(mono, "eases back out monotonically after the wall is gone")
	ok(max_step < 0.5, "ease-out has no pop (max %.3f m/frame)" % max_step)
	near(trace[-1], 3.8, 0.08, "back to full arm")
	ok(not rig.get_state()["occluded"], "occlusion cleared")
	# camera-only layer (godot_slice CameraColliders layer 5) is respected; a layer the mask doesn't include is not
	var cam_only := wall(Vector3(0, 1.5, 2.0), Vector3(6, 4, 0.3), CameraRig.CAMERA_ONLY_LAYER)
	await frames(4)
	ok(cam_dist() < 2.0, "camera-only wall (layer 5) blocks the camera")
	cam_only.queue_free()
	var ghost := wall(Vector3(0, 1.5, 2.0), Vector3(6, 4, 0.3), 1 << 7)
	await frames(60)
	ok(cam_dist() > 3.5, "a layer outside collision_mask is ignored")
	ghost.queue_free()
	# the walker's own capsule never blocks
	ok(rig.arm.get_hit_length() > 3.5, "own body excluded")

func t_shoulder() -> void:
	await fresh()
	var sides := []
	rig.shoulder_changed.connect(func(s): sides.append(s))
	ok(float(rig.cur["shoulder"]) > 0.3, "starts on right shoulder")
	rig.swap_shoulder()
	var trace: Array = []
	for i in 40:
		await frames(1)
		trace.append(float(rig.cur["shoulder"]))
	ok(sides == [-1], "shoulder_changed(-1)")
	near(trace[-1], -0.45, 0.02, "now on left shoulder")
	var max_step := 0.0
	for i in range(1, trace.size()):
		max_step = maxf(max_step, absf(trace[i] - trace[i - 1]))
	ok(max_step < 0.12, "swap glides (max %.3f m/frame)" % max_step)
	rig.swap_shoulder(-1)
	ok(sides.size() == 1, "swap to the same side is a no-op")
	# wall right beside the head on the left: the offset shrinks instead of clipping
	var w := wall(Vector3(-0.55, 1.5, 0), Vector3(0.2, 4, 6))
	await frames(10)
	ok(absf(float(rig.cur["shoulder"])) < 0.3 and float(rig.cur["shoulder"]) <= 0.0, "shoulder clearance near a wall (%.2f)" % float(rig.cur["shoulder"]))
	w.queue_free()

func t_aim() -> void:
	await fresh()
	var aims := []
	rig.aim_changed.connect(func(a): aims.append(a))
	rig.aim_magnification = 2.0
	rig.set_aiming(true)
	await frames(45)
	ok(aims == [true], "aim_changed(true)")
	near(rig.camera.fov, CamMath.fov_for_magnification(rig.settings.fov, 2.0), 0.4, "2x zoom fov")
	near(float(rig.cur["arm"]), 1.55, 0.05, "tight aim arm")
	# sway: measure peak with and without breath
	var peak_free := 0.0
	for i in 120:
		await frames(1)
		peak_free = maxf(peak_free, absf(rig.get_sway().x))
	ok(peak_free > 0.001, "aim sway present (%.4f rad)" % peak_free)
	var breaths := []
	rig.breath_changed.connect(func(h, a): breaths.append([h, a]))
	rig.set_breath_hold(true)
	await frames(5)
	var peak_hold := 0.0
	for i in 60:
		await frames(1)
		peak_hold = maxf(peak_hold, absf(rig.get_sway().x))
	ok(peak_hold < peak_free * 0.3, "breath hold steadies sway (%.4f vs %.4f)" % [peak_hold, peak_free])
	ok(breaths.size() > 0 and breaths[0][0] == true, "breath_changed(holding)")
	await frames(240)
	ok(not rig.breath["holding"] and float(rig.breath["penalty"]) >= 0.0, "air runs out -> forced exhale")
	# heart: sprinting raises sway
	rig.set_breath_hold(false)
	await frames(120)
	var calm := 0.0
	for i in 120:
		await frames(1)
		calm = maxf(calm, absf(rig.get_sway().x))
	rig.heart = 1.0
	var racing := 0.0
	for i in 120:
		await frames(1)
		racing = maxf(racing, absf(rig.get_sway().x))
	ok(racing > calm * 1.5, "high heart rate = more sway (%.4f vs %.4f)" % [racing, calm])
	# aim from first person zooms but keeps arm 0
	rig.set_aiming(false)
	rig.set_mode("first_person")
	rig.set_aiming(true)
	await frames(45)
	near(float(rig.cur["arm"]), 0.0, 0.02, "first-person aim keeps arm 0")
	near(rig.camera.fov, CamMath.fov_for_magnification(rig.settings.fov_first_person, 2.0), 0.4, "first-person zoom")
	# look_at_point puts the camera centre on the target
	rig.set_aiming(false)
	rig.set_mode("ots")
	rig.set_aiming(true)
	rig.heart = 0.0
	rig.settings.sway = 0.0
	var tp := Vector3(3, 1.4, -20)
	rig.look_at_point(tp)
	await frames(60)
	var ray := rig.get_aim_ray()
	var to: Vector3 = (tp - ray["origin"]).normalized()
	ok(to.angle_to(ray["direction"]) < deg_to_rad(0.5), "look_at_point aims the camera centre (%.2f deg)" % rad_to_deg(to.angle_to(ray["direction"])))
	rig.settings.sway = 1.0
	rig.set_aiming(false)
	ok(aims[-1] == false, "aim_changed(false)")

func t_climb() -> void:
	await fresh({"yaw": 1.2})
	walker.hint = {"climbing": true, "wall_normal": Vector3(0, 0, -1), "stamina": 0.5, "climb_focus": Vector3(0, 3.2, 0.3)}
	await frames(3)
	ok(rig.get_mode() == "climb", "auto climb from hint")
	await frames(150)
	near(float(rig.cur["arm"]), 6.2, 0.1, "climb pulls back to 6.2 m")
	ok(float(rig.cur["bias"]) > 0.25, "frames upward (bias %.2f rad)" % float(rig.cur["bias"]))
	near(CamMath.wrap_angle(float(rig.get_state()["view_yaw"]) - PI), 0.0, 0.1, "auto recentres to face the wall")
	ok(rig.camera.global_position.z < -3.0, "camera on the open side of the wall")
	near(rig.hud_stamina, 0.5, 1e-6, "stamina passed to HUD")
	ok(rig.global_position.y > 1.5, "pivot leans toward the next hold")
	rig.cycle_pov()
	ok(rig.get_mode() == "climb" and rig.pov_mode == "first_person", "POV key while climbing only changes the return mode")
	walker.hint = {"climbing": false}
	await frames(2)
	ok(rig.get_mode() == "first_person", "leaving the wall returns to the chosen POV")
	# player steering wins over recentre
	rig.cycle_pov()
	walker.hint = {"climbing": true, "wall_normal": Vector3(1, 0, 0)}
	await frames(2)
	var y0 := rig.yaw
	for i in 20:
		rig.add_look(0.01, 0.0)
		await frames(1)
	ok(rig.yaw > y0 + 0.1 or CamMath.wrap_angle(rig.yaw - y0) > 0.1, "manual look is not fought by recentre")
	walker.hint = {}
	rig.end_climb()

func t_framing() -> void:
	await fresh({"yaw": 0.4})
	var fr := []
	rig.framing_changed.connect(func(a, k): fr.append([a, k]))
	var speaker := Vector3(1.5, 0, -2.5)
	rig.frame_dialogue(speaker)
	ok(rig.get_mode() == "framing" and fr == [[true, "dialogue"]], "dialogue framing on")
	await frames(150)
	var want: Vector3 = rig.framing["cam"]
	ok(rig.camera.global_position.distance_to(want) < 0.25, "camera reaches the two-shot spot (%.2f m)" % rig.camera.global_position.distance_to(want))
	var look_dir := -rig.camera.global_transform.basis.z
	var to_look: Vector3 = ((rig.framing["look"] as Vector3) - rig.camera.global_position).normalized()
	ok(look_dir.angle_to(to_look) < deg_to_rad(3.0), "looking between the speakers")
	near(rig.camera.fov, 48.0, 0.5, "dialogue fov")
	rig.cycle_pov()
	ok(rig.get_mode() == "framing", "POV key doesn't break a framed shot")
	rig.release_framing()
	ok(rig.get_mode() == "first_person" and fr[-1] == [false, "dialogue"], "release returns to the (new) POV")
	rig.cycle_pov()
	await frames(90)
	near(float(rig.cur["arm"]), 3.8, 0.08, "back to OTS")
	rig.frame_sit(Vector3(0, 0, 0), 0.0)
	await frames(150)
	ok(rig.get_state()["framed"] == "sit" and rig.camera.global_position.y > 1.2, "sit framing")
	rig.frame_shot(Vector3(5, 3, 5), Vector3(0, 1, 0), 40.0, 0.0)
	await frames(2)
	ok(rig.camera.global_position.distance_to(Vector3(5, 3, 5)) < 0.1, "cutscene shot with halflife 0 cuts")
	near(rig.camera.fov, 40.0, 0.1, "cutscene fov")
	rig.release_framing()
	# godot_slice drop-in: pose_orbit(pivot, yaw, pitch, dist) = the old cam_pivot + spring shot; ignores walls
	var blocker := wall(Vector3(0, 1.5, 5.0), Vector3(8, 6, 0.3))
	rig.pose_orbit(Vector3(0, 1.4, 0), 0.0, -0.3, 9.0, 60.0)
	await frames(3)
	var expect := Vector3(0, 1.4, 0) + Basis(Vector3.UP, 0.0) * Basis(Vector3.RIGHT, -0.3) * Vector3(0, 0, 9.0)
	ok(rig.camera.global_position.distance_to(expect) < 0.1, "pose_orbit puts the camera where main.gd expects (%.2f m)" % rig.camera.global_position.distance_to(expect))
	blocker.queue_free()
	rig.release_framing()
	# external_look host (godot_slice player.gd keeps yaw/pitch): framing still converges and blends back without a pop
	await fresh({"yaw": 0.0})
	rig.external_look = true
	rig.frame_dialogue(Vector3(2, 0, -2))
	for i in 150:
		rig.set_look(0.0, -0.12)
		await frames(1)
	var want2: Vector3 = rig.framing["cam"]
	ok(rig.camera.global_position.distance_to(want2) < 0.3, "external_look: framing still converges (%.2f m)" % rig.camera.global_position.distance_to(want2))
	rig.release_framing()
	var prev_y: float = rig.get_state()["view_yaw"]
	var max_dy := 0.0
	for i in 150:
		rig.set_look(0.0, -0.12)
		await frames(1)
		var vy: float = rig.get_state()["view_yaw"]
		max_dy = maxf(max_dy, absf(CamMath.wrap_angle(vy - prev_y)))
		prev_y = vy
	ok(max_dy < 0.08, "external_look: release blends back (max %.3f rad/frame)" % max_dy)
	near(CamMath.wrap_angle(prev_y), 0.0, 0.01, "external_look: view back on the host yaw")
	rig.external_look = false

func t_accessibility() -> void:
	await fresh()
	rig.set_mode("first_person")
	rig.settings.head_bob = 1.0
	walker.hint = {"velocity": Vector3(0, 0, -3.3), "gait": "jog", "grounded": true}
	var bob_on := 0.0
	for i in 90:
		await frames(1)
		bob_on = maxf(bob_on, absf(rig.camera.position.y))
	ok(bob_on > 0.01, "head-bob present when on (%.3f m)" % bob_on)
	rig.settings.reduced_motion = true
	walker.hint = {"velocity": Vector3(0, 0, -5.2), "gait": "sprint", "grounded": true}
	var bob_off := 0.0
	for i in 90:
		await frames(1)
		bob_off = maxf(bob_off, absf(rig.camera.position.y))
	ok(bob_off < 1e-4, "reduced motion: no head-bob")
	near(rig.camera.fov, rig.settings.fov_first_person, 0.3, "reduced motion: no sprint FOV kick")
	rig.settings.reduced_motion = false
	rig.settings.head_bob = 0.0
	var bob_zero := 0.0
	for i in 30:
		await frames(1)
		bob_zero = maxf(bob_zero, absf(rig.camera.position.y))
	ok(bob_zero < 1e-4, "head-bob slider 0 = off")
	walker.hint = {}
	rig.settings.fov_first_person = 90.0
	await frames(90)
	near(rig.camera.fov, 90.0, 0.5, "FOV slider applies")
	rig.settings.fov_first_person = 72.0

func t_body() -> void:
	await fresh()
	rig.settings.fp_body = false
	rig.set_mode("first_person")
	await frames(30)
	ok(walker.body_calls.size() > 0 and walker.body_calls[-1] == [false, true], "FP without body hides it (%s)" % [walker.body_calls])
	rig.settings.fp_body = true
	await frames(40)
	ok(walker.body_calls[-1] == [true, true], "FP body toggle shows body (host hides head)")
	ok(rig.camera.position.z < -0.05, "eyes pushed forward when the body is visible (%.2f)" % rig.camera.position.z)
	rig.set_mode("ots")
	await frames(60)
	ok(rig.get_state()["body_visible"], "OTS body visible")
	var w := wall(Vector3(0, 1.5, 0.7), Vector3(6, 4, 0.2))
	await frames(6)
	ok(not rig.get_state()["body_visible"], "squeezed camera hides the body (no clipping into Jules)")
	w.queue_free()
	await frames(60)
	ok(rig.get_state()["body_visible"], "shown again when clear")

func t_look() -> void:
	await fresh({"yaw": 0.0, "pitch": 0.0})
	rig.add_look_mouse(Vector2(100, 0))
	near(rig.yaw, -deg_to_rad(2.2), 1e-5, "100 counts at sens 1 = 2.2 deg right")
	rig.settings.invert_y = true
	var p0 := rig.pitch
	rig.add_look_mouse(Vector2(0, 50))
	ok(rig.pitch > p0, "invert Y")
	rig.settings.invert_y = false
	rig.set_aiming(true)
	rig.aim_magnification = 2.0
	var y0 := rig.yaw
	rig.add_look_mouse(Vector2(100, 0))
	near(y0 - rig.yaw, deg_to_rad(2.2) * CamMath.zoom_sensitivity_scale(rig.settings.fov, CamMath.fov_for_magnification(rig.settings.fov, 2.0)), 1e-5, "zoom-scaled aim sensitivity")
	rig.set_aiming(false)
	y0 = rig.yaw
	rig.add_look_stick(Vector2(0.1, 0), 0.1)
	near(rig.yaw, y0, 1e-6, "stick deadzone")
	rig.add_look_stick(Vector2(1, 0), 0.1)
	near(y0 - rig.yaw, deg_to_rad(rig.settings.pad_yaw_rate * 0.1), 1e-4, "full stick = yaw rate")
	for i in 10:
		rig.add_look_stick(Vector2(1, 0), 0.1)
	var y1 := rig.yaw
	rig.add_look_stick(Vector2(1, 0), 0.1)
	ok(absf(CamMath.wrap_angle(y1 - rig.yaw)) > deg_to_rad(rig.settings.pad_yaw_rate * 0.1) * 1.3, "turn boost after holding the edge")
	rig.external_look = true
	y0 = rig.yaw
	rig.add_look(1.0, 0.0)
	ok(rig.yaw == y0, "external_look ignores add_look")
	rig.set_look(0.5, -0.1)
	await frames(2)
	near(rig.yaw, 0.5, 1e-5, "set_look drives yaw")
	rig.external_look = false
	# pitch limits ease back after FP -> OTS while looking up
	rig.set_mode("first_person")
	rig.pitch = 1.2
	await frames(10)
	rig.set_mode("ots")
	var pp: Array = []
	for i in 40:
		await frames(1)
		pp.append(rig.pitch)
	ok(pp[-1] <= float(CamRigModes.get_preset("ots")["pitch_max"]) + 0.01, "pitch eased into OTS limits (%.3f)" % pp[-1])
	ok(pp[0] > pp[-1], "eased, not snapped (first %.2f last %.2f)" % [pp[0], pp[-1]])
