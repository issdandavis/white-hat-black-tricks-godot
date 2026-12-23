extends SceneTree
## Dec 11 movement test (Graphy 2). Drives the real player.gd + HeroModel (Jules) on a flat floor with scripted
## input and logs, per physics tick: ground speed, target, facing, planted-foot world speed (foot slide), and per
## rendered frame (144 Hz): camera position (interpolated) for jitter. env OUT=<json path>. Extra args pass through
## (e.g. -- --old-loco for the before run).
var player: CharacterBody3D
var t := 0.0
var rows := []
var cam_rows := []
var _pf := {}
var phase := ""
var _phys := 0
const SCRIPT := [
	# [t_start, phase name, {action: strength}, forced gait]
	[0.0, "idle", {}, ""],
	[0.6, "walk_full", {"move_forward": 1.0}, ""],
	[3.6, "stop_walk", {}, ""],
	[4.6, "walk_half_tilt", {"move_forward": 0.42}, ""],
	[7.0, "stop2", {}, ""],
	[7.8, "jog", {"move_forward": 1.0}, "jog"],
	[10.8, "sprint", {"move_forward": 1.0}, "sprint"],
	[13.8, "skid", {}, ""],
	[15.0, "flick_back_turn", {"move_back": 1.0}, ""],
	[16.2, "walk_back", {"move_back": 1.0}, ""],
	[17.4, "jog_back", {"move_back": 1.0}, "jog"],
	[19.0, "hard_reverse", {"move_forward": 1.0}, "jog"],
	[21.0, "jog_curve", {"move_forward": 1.0, "move_right": 0.6}, "jog"],
	[23.0, "walk_curve", {"move_left": 1.0}, ""],
	[25.0, "end_stop", {}, ""],
	[26.5, "done", {}, ""],
]

func _e(k: String, d: String) -> String:
	var v := OS.get_environment(k)
	return v if v != "" else d

var _ready_done := false
func _initialize() -> void:
	pass

func _setup() -> void:
	load("res://scripts/main.gd").setup_input()
	InputConfig.sprint_mode = "hold"
	var floor_b := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(400, 1, 400)
	cs.shape = bx
	floor_b.add_child(cs)
	floor_b.position.y = -0.5
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(400, 400)
	mi.mesh = pm
	mi.position.y = 0.5
	floor_b.add_child(mi)
	get_root().add_child(floor_b)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 30, 0)
	get_root().add_child(sun)
	player = CharacterBody3D.new()
	player.set_script(load("res://scripts/player.gd"))
	get_root().add_child(player)
	player.global_position = Vector3(0, 0.05, 0)

func _phase_at(tt: float) -> Array:
	var cur: Array = SCRIPT[0]
	for s in SCRIPT:
		if tt >= float(s[0]):
			cur = s
	return cur

func _physics_process(delta: float) -> bool:
	return false

func _process(delta: float) -> bool:
	if not _ready_done:
		_ready_done = true
		_setup()
		return false
	if player == null or not player.is_inside_tree():
		return false
	# input + logging run from the frame loop; physics ticks are counted via Engine
	t += delta
	var ph := _phase_at(t)
	if ph[1] != phase:
		phase = ph[1]
		for a in ["move_forward", "move_back", "move_left", "move_right"]:
			Input.action_release(a)
		var acts: Dictionary = ph[2]
		for a in acts:
			Input.action_press(a, float(acts[a]))
		player.call("set_gait", ph[3])
	if phase == "done":
		_finish()
		return true
	var pf := Engine.get_physics_frames()
	var cam: Camera3D = player.get("camera")
	cam_rows.append([t, phase, cam.get_global_transform_interpolated().origin, player.get_global_transform_interpolated().origin])
	if pf != _phys:
		_phys = pf
		var m: Node3D = player.get("model")
		var skel: Skeleton3D = m.get("_skel") if m.get("_skel") else null
		var feet := []
		if skel:
			for b in ["foot_l", "foot_r", "ball_l", "ball_r"]:
				var id := skel.find_bone(b)
				feet.append(skel.global_transform * skel.get_bone_global_pose(id).origin if id >= 0 else Vector3.ZERO)
		var hv := Vector2(player.velocity.x, player.velocity.z)
		rows.append({"t": t, "phase": phase, "spd": hv.length(), "yaw": rad_to_deg(m.rotation.y), "shot": m.get("shot"), "loco": "%s|%s|%s" % [m.get("_clip"), str(snappedf(m.get("loco_blend").rate, 0.01)) + "/" + str(snappedf(m.get("loco_blend").blend_pos, 0.01)) if m.get("loco_blend") else "-", m.get("gait_hint")], "feet": feet, "pos": player.global_position})
	return false

func _finish() -> void:
	# planted-foot slide: for each physics row, the lower of the two balls; its horizontal world speed vs previous tick
	var slide_by_phase := {}
	var speed_trace := []
	for i in range(1, rows.size()):
		var a: Dictionary = rows[i - 1]
		var b: Dictionary = rows[i]
		var dt: float = b["t"] - a["t"]
		speed_trace.append([snappedf(b["t"], 0.001), snappedf(b["spd"], 0.001), snappedf(b["yaw"], 0.1), b["phase"], b["shot"], (b["feet"] as Array).map(func(f): return [snappedf(f.x, 0.0001), snappedf(f.y, 0.0001), snappedf(f.z, 0.0001)]), b["loco"]])
		if (b["feet"] as Array).size() < 4 or dt <= 0.0:
			continue
		var fa: Array = a["feet"]
		var fb: Array = b["feet"]
		# the planted foot = the lower ball (toe) joint; only count it when it is near the ground
		var k := 2 if fb[2].y < fb[3].y else 3
		if fb[k].y > 0.09:
			continue
		var v := Vector2(fb[k].x - fa[k].x, fb[k].z - fa[k].z).length() / dt
		slide_by_phase.get_or_add(b["phase"], []).append(v)
	var summary := {}
	var all := []
	for ph in slide_by_phase:
		var arr: Array = slide_by_phase[ph]
		arr.sort()
		all += arr
		summary[ph] = {"n": arr.size(), "median_mps": snappedf(arr[arr.size() / 2], 0.001), "p90_mps": snappedf(arr[int(arr.size() * 0.9)], 0.001)}
	all.sort()
	summary["ALL"] = {"n": all.size(), "median_mps": snappedf(all[all.size() / 2], 0.001), "p90_mps": snappedf(all[int(all.size() * 0.9)], 0.001)}
	# camera jitter in steady phases: coefficient of variation of per-frame camera travel, and of the
	# on-screen player offset (player relative to camera) frame to frame
	var jit := {}
	for ph in ["walk_full", "jog", "sprint"]:
		var steps := []
		var rel := []
		for i in range(1, cam_rows.size()):
			if cam_rows[i][1] != ph or cam_rows[i - 1][1] != ph or cam_rows[i][0] - SCRIPT.filter(func(s): return s[1] == ph)[0][0] < 1.2:
				continue
			steps.append((cam_rows[i][2] - cam_rows[i - 1][2]).length())
			rel.append(((cam_rows[i][3] - cam_rows[i][2]) - (cam_rows[i - 1][3] - cam_rows[i - 1][2])).length())
		if steps.size() > 4:
			var mean := 0.0
			for s in steps: mean += s
			mean /= steps.size()
			var vr := 0.0
			for s in steps: vr += (s - mean) * (s - mean)
			var relm := 0.0
			for r in rel: relm += r
			jit[ph] = {"frames": steps.size(), "cam_step_mean_m": snappedf(mean, 0.0001), "cam_step_cv": snappedf(sqrt(vr / steps.size()) / maxf(mean, 1e-6), 0.001), "player_on_screen_wobble_mm": snappedf(relm / rel.size() * 1000.0, 0.01)}
	var out := {"args": OS.get_cmdline_user_args(), "foot_slide": summary, "camera": jit, "moves": player.get("log_moves"), "trace": speed_trace}
	var f := FileAccess.open(_e("OUT", "/tmp/loco.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(out, " "))
	print("LOCO_TEST_DONE ", JSON.stringify({"foot_slide_ALL": summary["ALL"], "camera": jit}))
