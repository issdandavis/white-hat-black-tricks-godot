class_name EmbodiedBody
extends Node3D
## A physics humanoid that moves only through joint motors (MIT, original). No animations: every motion comes from
## PD torques (or raw normalised torques) applied to 13 rigid parts joined by limited Generic6DOF joints.
##
##   var body := EmbodiedBody.new(); add_child(body); body.reset("quadruped", 7)
##   body.apply_action(PackedFloat32Array([...18 values in -1..1...]))   # target joint angles (or torques)
##   var obs := body.get_observation()                                   # 58 floats, see EmbodiedBodySpec.obs_names()
##   body.set_policy(EmbodiedPolicy.load_json("res://addons/embodied_body/policies/crawl.json")); body.policy_enabled = true
##
## Deterministic: fixed physics step, fixed part/joint creation order, seeded pose noise. Call physics_tick() yourself
## (manual_step = true, e.g. the trainer arena) or let _physics_process drive it.
## See EmbodiedBodySpec for the frame (faces +Z, up +Y, left +X) and joint sign conventions.

signal fell(body: EmbodiedBody)
signal got_up(body: EmbodiedBody)
signal was_reset(body: EmbodiedBody, pose: String)

const MODES := ["target", "torque"]
## Godot's Generic6DOFJoint3D measures angles with the opposite sign to EmbodiedBodySpec (verified in tests),
## so joint limits are mirrored and motor velocities negated.
const MOTOR_SIGN := -1.0

@export var group := 0                  ## collision group 0..29: bodies in different groups never touch each other
@export var start_pose := "stand"       ## pose used by _ready (when build_on_ready)
@export var build_on_ready := true
@export var action_repeat := 2          ## physics ticks per control step (60 Hz physics -> 30 Hz control)
@export var fall_head_height := 0.55    ## head below this after being upright = fell
@export var ground_mask := 1            ## collision mask of the ground/world for contact probes and collisions
@export var manual_step := false        ## true: someone else calls physics_tick() every physics frame
@export var servo_gain := 12.0          ## target-mode joint motor: velocity = gain * angle error (1/s), torque-capped
@export var servo_max_speed := 8.0      ## rad/s cap for target-mode joint motors
@export var limit_softness := 1.0       ## Generic6DOF angular limit/motor softness (Godot Physics default 0.5)
@export var limit_erp := 0.8            ## Generic6DOF angular error reduction (default 0.5)
@export var limit_damping := 1.0
@export var drive := "pd"               ## "pd": torque-limited PD torques (engine independent, default); "motor": engine joint motors (stiff on Jolt)
@export var armature := 0.3             ## extra rotational inertia per part (kg*m^2), like motor rotor inertia; keeps 60 Hz PD stable
@export var pd_coupling := 1.0          ## implicit-PD inertia multiplier (parts are coupled to the rest of the body)
@export var limit_stiffness := 600.0    ## extra one-sided torque (N*m/rad) when a joint passes its range
@export var balance_assist := 0.0       ## ankle "reflex" gain (rad of ankle target per rad of trunk lean); 0 = off
@export var balance_damping := 0.25     ## reflex gain on the lean rate (s)
@export var balance_lateral := 0.0      ## hip-roll reflex gain for sideways lean (signed; 0 = off)
@export var tendons_enabled := true     ## Jolt profile: tension-only tendon web (EmbodiedBodySpec.TENDONS)
@export var tendon_tone := 1.0          ## scales every tendon's stiffness and damping (0 = slack web)
@export var puppet_assist := 0.0        ## TRAINING ASSIST ONLY: upward force (N) on the trunk, fades to 0; never in the game
@export var show_tendons := false       ## debug overlay: draw the tendon web (needs a renderer)
@export var target_margin := 0.05       ## PD targets stay this far (rad) inside each joint range
@export var visual := false             ## add simple meshes per part (off for headless training)
@export var visual_color := Color(0.85, 0.62, 0.45)

var action_mode := "target"
var policy: EmbodiedPolicy = null
var policy_enabled := false
var pose := ""
var seed_used := 0
var parts: Array[RigidBody3D] = []
var joints: Array[Joint3D] = []           ## HingeJoint3D for 1-dof joints, Generic6DOFJoint3D for 2-dof
var tick := 0                            ## physics ticks since reset
var control_step := 0                    ## policy steps since reset
var energy_total := 0.0
var fallen := false
var upright := false
var last_torques := PackedFloat32Array()

var _dofs: Array = []
var _inertia := PackedFloat32Array()
var _action := PackedFloat32Array()
var _targets := PackedFloat32Array()
var _q := PackedFloat32Array()
var _qd := PackedFloat32Array()
var _energy_step := 0.0
var _total_mass := 0.0
var _part_mass := PackedFloat32Array()
var _dof_parent := PackedInt32Array()
var _dof_child := PackedInt32Array()
var _dof_axis := PackedInt32Array()     # 0 = pitch (parent X), 1 = roll (child Z after pitch), 2 = yaw (child Y)
var _lo := PackedFloat32Array()
var _hi := PackedFloat32Array()
var _kp := PackedFloat32Array()
var gain_profile := "godotphysics"
var _jolt := EmbodiedBodySpec.engine_key() == "jolt"
var _kd := PackedFloat32Array()
var _tmax := PackedFloat32Array()
var _joint_dofs: Array = []             # per joint: [dof index or -1 for x, for z, for y]
var _extras := PackedFloat32Array()
var _red_inertia := PackedFloat32Array()
var _motors_on := false
var _contacts := {}
var _tendons: Array = []              # per tendon: {a, b, pa: [local pts], pb, na, nb, k, c, l0, name}
var tendon_tension := PackedFloat32Array()
var tendon_tone_each := PackedFloat32Array()   ## per-tendon tone multiplier (set_tendon_tone), default 1
var _tendon_group := PackedInt32Array()
var tendon_group_tones := PackedFloat32Array()  ## policy-modulated group tones (spine, hips, knees, ankles), default 1
var last_web_forces: Array = []       # per tendon: [force on a (Vector3), force on b (Vector3), weights a, weights b]
var last_web_net_force := Vector3.ZERO
var last_puppet_force := Vector3.ZERO
var _overlay: MeshInstance3D = null


func _init() -> void:
	_dofs = EmbodiedBodySpec.dofs()
	_inertia = EmbodiedBodySpec.dof_inertia()
	_total_mass = EmbodiedBodySpec.total_mass()
	for p in EmbodiedBodySpec.parts():
		_part_mass.append(float(p["mass"]))
	for ji in EmbodiedBodySpec.joints().size():
		_joint_dofs.append([-1, -1, -1])
	for i in _dofs.size():
		var d: Dictionary = _dofs[i]
		var j: Dictionary = EmbodiedBodySpec.joints()[d["joint"]]
		_dof_parent.append(EmbodiedBodySpec.part_index(j["parent"]))
		_dof_child.append(EmbodiedBodySpec.part_index(j["child"]))
		var axi := {"x": 0, "z": 1, "y": 2}[d["axis"]] as int
		_dof_axis.append(axi)
		_joint_dofs[d["joint"]][axi] = i
		_lo.append(d["lo"]); _hi.append(d["hi"]); _kp.append(d["kp"]); _kd.append(d["kd"]); _tmax.append(d["tmax"])
	_q.resize(_dofs.size()); _qd.resize(_dofs.size()); _action.resize(_dofs.size()); _targets.resize(_dofs.size())
	last_torques.resize(_dofs.size())
	apply_gain_profile(EmbodiedBodySpec.engine_key())
	_tendons.clear()
	for t in EmbodiedBodySpec.tendons():
		_tendons.append({"name": t["name"], "a": EmbodiedBodySpec.part_index(t["a"]), "b": EmbodiedBodySpec.part_index(t["b"]),
			"pa": EmbodiedBodySpec.patch_points(t["pa"]), "pb": EmbodiedBodySpec.patch_points(t["pb"]),
			"na": (t["pa"][1] as Vector3).normalized(), "nb": (t["pb"][1] as Vector3).normalized(),
			"ca": t["pa"][0], "cb": t["pb"][0], "k": float(t["k"]), "c": float(t["c"]), "pre": float(t["pre"]), "l0": 0.0})
	tendon_tension.resize(_tendons.size())
	tendon_tone_each.resize(_tendons.size())
	tendon_tone_each.fill(1.0)
	_tendon_group.resize(_tendons.size())
	for ti in _tendons.size():
		_tendon_group[ti] = EmbodiedBodySpec.tendon_group_index(str(_tendons[ti]["name"]))
	tendon_group_tones.resize(EmbodiedBodySpec.TENDON_GROUPS.size() if not _tendons.is_empty() else 0)
	tendon_group_tones.fill(1.0)
	_init_tendon_lengths()
	if _jolt:
		drive = "motor"   # Jolt solves joint motors inside its constraint solver: stiff and stable at 60 Hz
		# soft servos + a stiff tendon web: a still body stood 30 s in 15/16 seeds (servo 12 without web: ~10 s median)
		servo_gain = 3.0
		tendon_tone = 2.0


## Switch joint gains to a named profile ("godotphysics" = spec table, "jolt" = EmbodiedBodySpec.GAIN_PROFILES.jolt).
## Chosen automatically from the project's physics engine when the body is created.
func apply_gain_profile(profile: String) -> void:
	gain_profile = profile
	var over: Dictionary = EmbodiedBodySpec.GAIN_PROFILES.get(profile, {})
	for i in _dofs.size():
		var d: Dictionary = _dofs[i]
		var g: Array = over.get(d["name"], [d["kp"], d["kd"], d["tmax"]])
		_kp[i] = g[0]; _kd[i] = g[1]; _tmax[i] = g[2]


## Rest lengths from the stand pose (minus pretension), so the web holds the stand like a tensegrity.
func _init_tendon_lengths() -> void:
	if _tendons.is_empty():
		return
	var xf := EmbodiedBodySpec.forward_kinematics(EmbodiedBodySpec.pose_q("stand"), float(EmbodiedBodySpec.pose_def("stand").get("root_x", 0.0)))
	for t in _tendons:
		var pa: Vector3 = (xf[t["a"]] as Transform3D) * (t["ca"] as Vector3)
		var pb: Vector3 = (xf[t["b"]] as Transform3D) * (t["cb"] as Vector3)
		t["l0"] = pa.distance_to(pb) * (1.0 - float(t["pre"]))


## Tone of one tendon by name (0 = slack .. 2 = twice as stiff); returns false for an unknown name.
func set_tendon_tone(tendon_name: String, tone: float) -> bool:
	for i in _tendons.size():
		if _tendons[i]["name"] == tendon_name:
			tendon_tone_each[i] = clampf(tone, 0.0, 2.0)
			return true
	return false


func tendon_group_count() -> int:
	return EmbodiedBodySpec.TENDON_GROUPS.size() if not _tendons.is_empty() else 0


func tendon_names() -> PackedStringArray:
	var out := PackedStringArray()
	for t in _tendons:
		out.append(t["name"])
	return out


## Patch weights: points whose outward normal faces the pull carry more of it (the pull follows the surface as the
## part rotates). Always > 0 and summing to 1.
static func _patch_weights(rb: RigidBody3D, n_local: Vector3, pts: Array, u: Vector3) -> PackedFloat32Array:
	var w := PackedFloat32Array()
	var n := rb.global_basis * n_local
	var total := 0.0
	for i in pts.size():
		# spread the normal per point toward the point's offset from the patch centre, so points differ
		var off := rb.global_basis * ((pts[i] as Vector3) - (pts[0] as Vector3 + pts[3] as Vector3) * 0.5)
		var ni := (n + off * 8.0).normalized()
		var wi := maxf(0.05, ni.dot(u))
		w.append(wi)
		total += wi
	for i in w.size():
		w[i] /= total
	return w


func _apply_tendons() -> void:
	last_web_forces.clear()
	last_web_net_force = Vector3.ZERO
	if _tendons.is_empty() or not tendons_enabled or tendon_tone <= 0.0:
		tendon_tension.fill(0.0)
		return
	for i in _tendons.size():
		var t: Dictionary = _tendons[i]
		var ra := parts[t["a"]]
		var rb := parts[t["b"]]
		var ca: Vector3 = ra.global_transform * (t["ca"] as Vector3)
		var cb: Vector3 = rb.global_transform * (t["cb"] as Vector3)
		var d := cb - ca
		var l := d.length()
		if l < 1e-5:
			tendon_tension[i] = 0.0
			continue
		var u := d / l
		var va := ra.linear_velocity + ra.angular_velocity.cross(ca - ra.global_position)
		var vb := rb.linear_velocity + rb.angular_velocity.cross(cb - rb.global_position)
		var tone := tendon_tone * tendon_tone_each[i]
		var f := tone * (float(t["k"]) * (l - float(t["l0"])) + float(t["c"]) * (vb - va).dot(u))
		f = clampf(f, 0.0, 6000.0)            # tension only: a cable pulls, never pushes
		tendon_tension[i] = f
		if f <= 0.0:
			last_web_forces.append([Vector3.ZERO, Vector3.ZERO, PackedFloat32Array(), PackedFloat32Array()])
			continue
		var wa := _patch_weights(ra, t["na"], t["pa"], u)
		var wb := _patch_weights(rb, t["nb"], t["pb"], -u)
		var fa := Vector3.ZERO
		var fb := Vector3.ZERO
		for k in wa.size():
			var pw: Vector3 = ra.global_transform * (t["pa"][k] as Vector3)
			ra.apply_force(u * f * wa[k], pw - ra.global_position)
			fa += u * f * wa[k]
		for k in wb.size():
			var pw2: Vector3 = rb.global_transform * (t["pb"][k] as Vector3)
			rb.apply_force(-u * f * wb[k], pw2 - rb.global_position)
			fb += -u * f * wb[k]
		last_web_forces.append([fa, fb, wa, wb])
		last_web_net_force += fa + fb      # what was actually applied: equal and opposite, so ~0


func _apply_puppet() -> void:
	last_puppet_force = Vector3.ZERO
	if puppet_assist <= 0.0 or parts.is_empty():
		return
	var f := Vector3.UP * puppet_assist
	var ti := EmbodiedBodySpec.part_index("torso")
	parts[ti].apply_central_force(f)
	last_puppet_force = f


## Sum of all internal web forces this tick (exactly zero: every cable pulls both ends equally) plus the puppet assist.
func external_assist_force() -> Vector3:
	return last_web_net_force + last_puppet_force


func _update_overlay() -> void:
	if not show_tendons or _tendons.is_empty():
		if _overlay != null:
			_overlay.visible = false
		return
	if _overlay == null:
		_overlay = MeshInstance3D.new()
		_overlay.top_level = true
		_overlay.mesh = ImmediateMesh.new()
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.vertex_color_use_as_albedo = true
		m.no_depth_test = true
		_overlay.material_override = m
		add_child(_overlay)
	_overlay.visible = true
	_overlay.global_transform = Transform3D.IDENTITY
	var im := _overlay.mesh as ImmediateMesh
	im.clear_surfaces()
	im.surface_begin(Mesh.PRIMITIVE_LINES)
	for i in _tendons.size():
		var t: Dictionary = _tendons[i]
		var ra := parts[t["a"]]
		var rb := parts[t["b"]]
		var col := Color(0.3, 0.9, 1.0).lerp(Color(1.0, 0.25, 0.2), clampf(tendon_tension[i] / 1500.0, 0.0, 1.0))
		var ca: Vector3 = ra.global_transform * (t["ca"] as Vector3)
		var cb: Vector3 = rb.global_transform * (t["cb"] as Vector3)
		for k in 4:      # each patch point fans into the cable: a small web on both surfaces
			for pair in [[ra, t["pa"][k], ca], [rb, t["pb"][k], cb]]:
				im.surface_set_color(col)
				im.surface_add_vertex((pair[0] as RigidBody3D).global_transform * (pair[1] as Vector3))
				im.surface_set_color(col)
				im.surface_add_vertex(pair[2])
		im.surface_set_color(col)
		im.surface_add_vertex(ca)
		im.surface_set_color(col)
		im.surface_add_vertex(cb)
	im.surface_end()


func _ready() -> void:
	if build_on_ready and parts.is_empty():
		reset(start_pose)


func _physics_process(delta: float) -> void:
	if not manual_step and not parts.is_empty():
		physics_tick(delta)


func dof_count() -> int:
	return _dofs.size()


func obs_dim() -> int:
	return EmbodiedBodySpec.obs_dim()


func dof_names() -> PackedStringArray:
	var out := PackedStringArray()
	for d in _dofs:
		out.append(d["name"])
	return out


func limits() -> Array:
	return [_lo.duplicate(), _hi.duplicate()]


func set_policy(p: EmbodiedPolicy, enable := true) -> void:
	policy = p
	policy_enabled = enable and p != null


## Rebuild the body in a start pose ("stand", "supine", "prone", "quadruped" or a Dictionary {"root_x", "q"}).
## noise = uniform +-noise radians added to every dof (seeded). Returns the pose name.
func reset(pose_name: Variant = "stand", rng_seed := 0, noise := 0.0) -> String:
	_clear()
	var pdef: Dictionary
	if pose_name is Dictionary:
		pdef = pose_name
		pose = "custom"
	else:
		pose = str(pose_name) if EmbodiedBodySpec.POSES.has(str(pose_name)) else "stand"
		pdef = EmbodiedBodySpec.pose_def(pose)
	seed_used = rng_seed
	var rng := RandomNumberGenerator.new()
	rng.seed = rng_seed
	var q := PackedFloat32Array()
	for d in _dofs:
		var v := float(pdef.get("q", {}).get(d["name"], 0.0))
		if noise > 0.0:
			v += rng.randf_range(-noise, noise)
		q.append(clampf(v, d["lo"], d["hi"]))
	var rest := EmbodiedBodySpec.forward_kinematics(PackedFloat32Array(), 0.0, Vector3.ZERO, 0.0)
	var posed := EmbodiedBodySpec.forward_kinematics(q, float(pdef.get("root_x", 0.0)))
	var layer := 1 << (1 + clampi(group, 0, 29))
	for i in EmbodiedBodySpec.parts().size():
		var spec: Dictionary = EmbodiedBodySpec.parts()[i]
		var rb := RigidBody3D.new()
		rb.name = spec["name"]
		rb.mass = spec["mass"]
		rb.can_sleep = false
		rb.collision_layer = layer
		rb.collision_mask = ground_mask | layer
		var mat := PhysicsMaterial.new()
		mat.friction = 1.0 if (spec["name"].begins_with("foot") or spec["name"].begins_with("lower_arm") or spec["name"].begins_with("shin")) else 0.8
		rb.physics_material_override = mat
		var cs := CollisionShape3D.new()
		if spec["shape"] == "box":
			var bs := BoxShape3D.new()
			bs.size = spec["size"]
			cs.shape = bs
		else:
			var c := CapsuleShape3D.new()
			c.radius = spec["radius"]
			c.height = spec["height"]
			cs.shape = c
		if _jolt:
			cs.shape.margin = 0.004   # Jolt rounds convex shapes by the margin: 4 cm made the 6 cm feet rock like rockers
		rb.add_child(cs)
		if visual:
			rb.add_child(_make_visual(spec, i))
		rb.inertia = _part_inertia(spec) + Vector3.ONE * armature
		rb.transform = rest[i]
		add_child(rb)
		parts.append(rb)
	for ji in EmbodiedBodySpec.joints().size():
		var jn := _make_joint(ji)
		var j: Dictionary = EmbodiedBodySpec.joints()[ji]
		add_child(jn)
		jn.node_a = jn.get_path_to(parts[EmbodiedBodySpec.part_index(j["parent"])])
		jn.node_b = jn.get_path_to(parts[EmbodiedBodySpec.part_index(j["child"])])
		joints.append(jn)
	_red_inertia.resize(_dofs.size())
	for i in _dofs.size():
		_red_inertia[i] = _dof_reduced_inertia(i)
	var origin := global_transform
	for i in parts.size():
		var t: Transform3D = posed[i]
		parts[i].global_transform = origin * t
		parts[i].linear_velocity = Vector3.ZERO
		parts[i].angular_velocity = Vector3.ZERO
	tick = 0
	control_step = 0
	energy_total = 0.0
	_energy_step = 0.0
	fallen = false
	tendon_tone_each.fill(1.0)
	tendon_group_tones.fill(1.0)
	set_target_angles(q)
	_read_joints()
	var head_y := parts[2].global_position.y - global_position.y
	upright = head_y > fall_head_height + 0.15
	was_reset.emit(self, pose)
	return pose


## 1-dof joints (pitch only) are HingeJoint3D (hinge axis = parent X), 2-dof joints are Generic6DOFJoint3D with the
## twist (Y) locked. Godot measures joint angles with the opposite sign to EmbodiedBodySpec (checked by the tests), so
## engine limits are mirrored.
func _make_visual(spec: Dictionary, i: int) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = "Visual"
	if spec["shape"] == "box":
		var bm := BoxMesh.new()
		bm.size = spec["size"]
		mi.mesh = bm
	else:
		var cm := CapsuleMesh.new()
		cm.radius = spec["radius"]
		cm.height = spec["height"]
		cm.radial_segments = 16
		cm.rings = 4
		mi.mesh = cm
	var m := StandardMaterial3D.new()
	var nm: String = spec["name"]
	var col := visual_color
	if nm.ends_with("_l"):
		col = col.lerp(Color(0.25, 0.55, 0.95), 0.45)   # left side tinted blue, right side orange: easy to read gaits
	elif nm.ends_with("_r"):
		col = col.lerp(Color(0.95, 0.45, 0.15), 0.45)
	elif nm == "head":
		col = Color(0.95, 0.85, 0.7)
	m.albedo_color = col
	m.roughness = 0.7
	mi.material_override = m
	return mi


func _make_joint(ji: int) -> Joint3D:
	var j: Dictionary = EmbodiedBodySpec.joints()[ji]
	var lims := {"x": [0.0, 0.0], "y": [0.0, 0.0], "z": [0.0, 0.0]}
	for d in j["dofs"]:
		lims[d[1]] = [-float(d[3]), -float(d[2])]   # mirrored: see MOTOR_SIGN
	if j["dofs"].size() == 1 and j["dofs"][0][1] == "x":
		var h := HingeJoint3D.new()
		h.name = "j_" + j["name"]
		h.transform = Transform3D(Basis(Vector3.UP, PI / 2.0), j["anchor"])   # hinge Z axis -> world X
		h.set_flag(HingeJoint3D.FLAG_USE_LIMIT, true)
		h.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, lims["x"][0])
		h.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, lims["x"][1])
		if not _jolt:
			h.set_param(HingeJoint3D.PARAM_LIMIT_SOFTNESS, limit_softness)
		h.set_param(HingeJoint3D.PARAM_LIMIT_RELAXATION, 1.0)
		h.set_param(HingeJoint3D.PARAM_LIMIT_BIAS, 0.3)
		return h
	var jn := Generic6DOFJoint3D.new()
	jn.name = "j_" + j["name"]
	jn.transform = Transform3D(Basis(), j["anchor"])
	jn.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, lims["x"][0])
	jn.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, lims["x"][1])
	jn.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, lims["y"][0])
	jn.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, lims["y"][1])
	jn.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, lims["z"][0])
	jn.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, lims["z"][1])
	for ax in ["x", "y", "z"]:
		if not _jolt:   # Jolt ignores (and warns about) these; its limits are hard
			jn.call("set_param_" + ax, Generic6DOFJoint3D.PARAM_ANGULAR_LIMIT_SOFTNESS, limit_softness)
			jn.call("set_param_" + ax, Generic6DOFJoint3D.PARAM_ANGULAR_ERP, limit_erp)
			jn.call("set_param_" + ax, Generic6DOFJoint3D.PARAM_ANGULAR_DAMPING, limit_damping)
	for ax in ["x", "y", "z"]:
		var di := -1
		for k in _dofs.size():
			if _dofs[k]["joint"] == ji and _dofs[k]["axis"] == ax:
				di = k
		_set_motor(jn, ax, false, 0.0, _tmax[di] if di >= 0 else 0.0)
	return jn


func _clear() -> void:
	for j in joints:
		if is_instance_valid(j):
			remove_child(j)
			j.free()
	for p in parts:
		if is_instance_valid(p):
			remove_child(p)
			p.free()
	joints.clear()
	parts.clear()


## Normalised action in -1..1 per dof (clamped; NaN -> 0). mode "target": maps to joint angle targets within limits;
## "torque": fraction of each joint's max torque. Returns the clamped action actually used.
func apply_action(a: PackedFloat32Array, mode := "") -> PackedFloat32Array:
	if mode != "":
		action_mode = mode if mode in MODES else "target"
	for i in _dofs.size():
		var v := a[i] if i < a.size() else 0.0
		if is_nan(v):
			v = 0.0
		v = clampf(v, -1.0, 1.0)
		_action[i] = v
		var m := minf(target_margin, 0.25 * (_hi[i] - _lo[i]))
		_targets[i] = (_lo[i] + m) + (v + 1.0) * 0.5 * (_hi[i] - _lo[i] - 2.0 * m)
	if not _tendons.is_empty() and a.size() > _dofs.size():
		var ng := mini(a.size() - _dofs.size(), tendon_group_tones.size())
		for g in ng:
			var tv := a[_dofs.size() + g]
			if is_nan(tv):
				tv = 0.0
			tendon_group_tones[g] = clampf(1.0 + clampf(tv, -1.0, 1.0), 0.0, 2.0)
		for ti in _tendons.size():
			var g := _tendon_group[ti]
			if g >= 0 and g < ng:
				tendon_tone_each[ti] = tendon_group_tones[g]
	return _action.duplicate()


## Hold joint angles (radians, clamped to limits) with the PD motors.
func set_target_angles(q: PackedFloat32Array) -> void:
	var a := PackedFloat32Array()
	for i in _dofs.size():
		var m := minf(target_margin, 0.25 * (_hi[i] - _lo[i]))
		var v := clampf(q[i] if i < q.size() else 0.0, _lo[i] + m, _hi[i] - m)
		a.append(2.0 * (v - _lo[i] - m) / (_hi[i] - _lo[i] - 2.0 * m) - 1.0)
	apply_action(a, "target")


func get_action() -> PackedFloat32Array:
	return _action.duplicate()


func get_targets() -> PackedFloat32Array:
	return _targets.duplicate()


func control_time() -> float:
	return float(control_step) * float(action_repeat) / float(Engine.physics_ticks_per_second)


## One physics frame of control: (every action_repeat ticks) run the built-in policy, then PD motors -> torques.
func physics_tick(delta: float) -> void:
	if parts.is_empty():
		return
	if tick % maxi(action_repeat, 1) == 0:
		if policy_enabled and policy != null:
			apply_action(policy.act(get_observation(), control_time()), "target")
		control_step += 1
	_read_joints()
	_apply_motors(delta)
	_apply_tendons()
	_apply_puppet()
	if show_tendons:
		_update_overlay()
	tick += 1
	if tick % maxi(action_repeat, 1) == 0:
		_update_fall()


func _read_joints() -> void:
	for ji in joints.size():
		var jd: Array = _joint_dofs[ji]
		var d0 := int(jd[0]) if int(jd[0]) >= 0 else (int(jd[1]) if int(jd[1]) >= 0 else int(jd[2]))
		var p := parts[_dof_parent[d0]]
		var c := parts[_dof_child[d0]]
		var bp := p.global_basis.orthonormalized()
		var bc := c.global_basis.orthonormalized()
		var e := (bp.transposed() * bc).get_euler(EmbodiedBodySpec.EULER_ORDER)
		var w := c.angular_velocity - p.angular_velocity
		# Euler angles wrap at +-PI; put each angle on the branch nearest its range centre so an over-bent joint
		# (e.g. an elbow folded past its stop) reads as over-bent instead of wrapping to the other end of the range,
		# which used to make the PD and limit torques push it further the wrong way.
		if int(jd[0]) >= 0:
			e.x = _unwrap(e.x, jd[0])
		if int(jd[2]) >= 0:
			e.y = _unwrap(e.y, jd[2])
		if int(jd[0]) >= 0:
			_q[jd[0]] = e.x
			_qd[jd[0]] = w.dot(bp.x)
		if int(jd[1]) >= 0:
			_q[jd[1]] = e.z
			_qd[jd[1]] = w.dot((bp * Basis(Vector3.RIGHT, e.x)).z)
		if int(jd[2]) >= 0:
			_q[jd[2]] = e.y
			_qd[jd[2]] = w.dot(bc.y)


func _unwrap(a: float, i: int) -> float:
	var c := 0.5 * (_lo[i] + _hi[i])
	return c + wrapf(a - c, -PI, PI)


static func _part_inertia(spec: Dictionary) -> Vector3:
	var m := float(spec["mass"])
	if spec["shape"] == "box":
		var e: Vector3 = spec["size"]
		return Vector3(e.y * e.y + e.z * e.z, e.x * e.x + e.z * e.z, e.x * e.x + e.y * e.y) * (m / 12.0)
	var r := float(spec["radius"])
	var h := float(spec["height"])
	var side := m * (3.0 * r * r + h * h) / 12.0
	return Vector3(side, 0.5 * m * r * r, side)


func _dof_world_axis(i: int, p: RigidBody3D, c: RigidBody3D) -> Vector3:
	match _dof_axis[i]:
		0:
			return p.global_basis.x.normalized()
		1:
			# Z after the X (pitch) rotation: for R = Rx*Rz*Ry this is the roll axis exactly
			return (p.global_basis.orthonormalized() * Basis(Vector3.RIGHT, _q[_joint_dof_x(i)] if _joint_dof_x(i) >= 0 else 0.0)).z
	return c.global_basis.y.normalized()


func _joint_dof_x(i: int) -> int:
	return int(_joint_dofs[_dofs[i]["joint"]][0])


func _dof_reduced_inertia(i: int) -> float:
	var ax: int = [0, 2, 1][_dof_axis[i]]
	var ip: float = (_part_inertia(EmbodiedBodySpec.parts()[_dof_parent[i]]) + Vector3.ONE * armature)[ax]
	var ic: float = (_part_inertia(EmbodiedBodySpec.parts()[_dof_child[i]]) + Vector3.ONE * armature)[ax]
	return ip * ic / (ip + ic)


static func _set_motor(jn: Joint3D, ax: String, on: bool, vel: float, limit: float) -> void:
	if jn is HingeJoint3D:
		var h := jn as HingeJoint3D
		if h.get_flag(HingeJoint3D.FLAG_ENABLE_MOTOR) != on:
			h.set_flag(HingeJoint3D.FLAG_ENABLE_MOTOR, on)
		if on:
			h.set_param(HingeJoint3D.PARAM_MOTOR_TARGET_VELOCITY, vel)
			h.set_param(HingeJoint3D.PARAM_MOTOR_MAX_IMPULSE, limit / float(Engine.physics_ticks_per_second))
		return
	var g := jn as Generic6DOFJoint3D
	if ax == "x":
		g.set_flag_x(Generic6DOFJoint3D.FLAG_ENABLE_MOTOR, on)
		g.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_MOTOR_TARGET_VELOCITY, vel)
		g.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_MOTOR_FORCE_LIMIT, limit)
	elif ax == "y":
		g.set_flag_y(Generic6DOFJoint3D.FLAG_ENABLE_MOTOR, on)
		g.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_MOTOR_TARGET_VELOCITY, vel)
		g.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_MOTOR_FORCE_LIMIT, limit)
	else:
		g.set_flag_z(Generic6DOFJoint3D.FLAG_ENABLE_MOTOR, on)
		g.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_MOTOR_TARGET_VELOCITY, vel)
		g.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_MOTOR_FORCE_LIMIT, limit)


func _apply_motors(dt: float) -> void:
	var reflex := 0.0
	var reflex_lat := 0.0
	if balance_assist > 0.0 and action_mode == "target" and not parts.is_empty():
		# ankle strategy: lean forward (trunk up-vector toward +Z) -> press the toes down, lean back -> lift them.
		# A reflex on top of the agent's targets (like a spinal reflex), never an animation; off by default.
		var pel := parts[0]
		var up := pel.global_basis.y
		if up.y > 0.6:
			var fwd_lean := up.dot(global_basis.z)
			var rate := pel.angular_velocity.dot(global_basis.x)
			reflex = balance_assist * fwd_lean + balance_damping * rate
			var left_lean := up.dot(global_basis.x)
			var lrate := -pel.angular_velocity.dot(global_basis.z)
			reflex_lat = balance_lateral * (left_lean + balance_damping * lrate)
	var step_energy := 0.0
	var motors_used := false
	var torque_mode := action_mode == "torque"
	for i in _dofs.size():
		var tau: float
		var jn := joints[_dofs[i]["joint"]]
		var ax: String = ["x", "z", "y"][_dof_axis[i]]
		var tgt := _targets[i]
		if reflex != 0.0 and str(_dofs[i]["name"]).begins_with("ankle"):
			tgt = clampf(tgt + reflex, _lo[i] + target_margin, _hi[i] - target_margin)
		elif reflex_lat != 0.0 and str(_dofs[i]["name"]).ends_with("_roll") and str(_dofs[i]["name"]).begins_with("hip"):
			tgt = clampf(tgt + reflex_lat, _lo[i] + target_margin, _hi[i] - target_margin)
		if torque_mode or drive == "pd":
			var ieff := _red_inertia[i] * pd_coupling
			if torque_mode:
				tau = _action[i] * _tmax[i]
			else:
				var kp := _kp[i]
				var kd := _kd[i]
				# implicit (backward-Euler) PD on the reduced inertia of the two parts: stable with a 60 Hz step
				tau = (kp * (tgt - _q[i]) - (kp * dt + kd) * _qd[i]) / (1.0 + (kp * dt * dt + kd * dt) / ieff)
			tau = clampf(tau, -_tmax[i], _tmax[i])
			var over := _q[i] - _hi[i] if _q[i] > _hi[i] else (_q[i] - _lo[i] if _q[i] < _lo[i] else 0.0)
			if over != 0.0 and signf(tau) == signf(over):
				tau *= maxf(0.0, 1.0 - absf(over) / 0.1)   # soft end stop: commanded torque fades out past the range
			if over != 0.0:   # joint range: the engine limit is soft, so help it (implicit, same inertia)
				var kl := limit_stiffness
				var dl := 2.0 * sqrt(kl * ieff)
				tau += (-kl * over - (kl * dt + dl) * _qd[i]) / (1.0 + (kl * dt * dt + dl * dt) / ieff)
			if _motors_on:
				_set_motor(jn, ax, false, 0.0, 0.0)
			var p := parts[_dof_parent[i]]
			var c := parts[_dof_child[i]]
			var axis := _dof_world_axis(i, p, c)
			c.apply_torque(axis * tau)
			p.apply_torque(-axis * tau)
		else:
			# torque-limited joint servo solved inside the physics engine (implicit, stable at 60 Hz):
			# drive velocity toward gain * error; the engine applies at most tmax N*m.
			var v := clampf(servo_gain * (tgt - _q[i]), -servo_max_speed, servo_max_speed)
			_set_motor(jn, ax, true, v * MOTOR_SIGN, _tmax[i])
			motors_used = true
			# effort estimate for the energy term (the engine does not report joint impulses)
			tau = clampf(_kp[i] * (tgt - _q[i]) - _kd[i] * _qd[i], -_tmax[i], _tmax[i])
		last_torques[i] = tau
		step_energy += absf(tau * _qd[i]) * dt
	_motors_on = motors_used
	_energy_step += step_energy
	energy_total += step_energy


func _update_fall() -> void:
	var head_y := parts[2].global_position.y - global_position.y
	if upright and head_y < fall_head_height:
		upright = false
		fallen = true
		fell.emit(self)
	elif not upright and head_y > fall_head_height + 0.15:
		upright = true
		if fallen:
			fallen = false
			got_up.emit(self)


func _ground_hit_y(from: Vector3) -> float:
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(from + Vector3.UP * 0.3, from + Vector3.DOWN * 3.0, ground_mask)
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return -INF
	return (hit["position"] as Vector3).y


func _probe_contacts() -> Dictionary:
	var out := {}
	for c in EmbodiedBodySpec.CONTACTS:
		var nm: String = c[0]
		if nm == "trunk":
			var touch := false
			for pn in EmbodiedBodySpec.trunk_parts():
				var pi_ := EmbodiedBodySpec.part_index(pn)
				var t := parts[pi_].global_transform
				var ext := EmbodiedBodySpec.down_extent(EmbodiedBodySpec.parts()[pi_], t.basis.orthonormalized())
				if t.origin.y - _ground_hit_y(t.origin) - ext < 0.03:
					touch = true
					break
			out[nm] = touch
			continue
		var pi2 := EmbodiedBodySpec.part_index(c[1])
		var t2 := parts[pi2].global_transform
		var pt: Vector3 = t2 * (c[2] as Vector3)
		var ext2 := float(c[3])
		if ext2 < 0.0:
			ext2 = EmbodiedBodySpec.down_extent(EmbodiedBodySpec.parts()[pi2], t2.basis.orthonormalized())
		out[nm] = pt.y - _ground_hit_y(pt) - ext2 < 0.03
	return out


## The 58-float observation (EmbodiedBodySpec.obs_names()). Also refreshes get_extras() / telemetry caches.
## energy_step in the extras = energy used since the previous observation.
func get_observation() -> PackedFloat32Array:
	_read_joints()
	var o := PackedFloat32Array()
	o.append_array(_q)
	o.append_array(_qd)
	var torso := parts[1]
	var bt := torso.global_basis.orthonormalized()
	var inv := bt.transposed()
	var up := inv * Vector3.UP
	var fwd := inv * Vector3.BACK   # world +Z
	var gyro := inv * torso.angular_velocity
	var com := Vector3.ZERO
	var comv := Vector3.ZERO
	for i in parts.size():
		com += parts[i].global_position * _part_mass[i]
		comv += parts[i].linear_velocity * _part_mass[i]
	com /= _total_mass
	comv /= _total_mass
	var base := global_position
	_contacts = _probe_contacts()
	var head_y := parts[2].global_position.y - base.y
	var pelvis_y := parts[0].global_position.y - base.y
	o.append_array(PackedFloat32Array([up.x, up.y, up.z, fwd.x, fwd.y, fwd.z, gyro.x, gyro.y, gyro.z, com.y - base.y,
		comv.x, comv.y, comv.z]))
	var nsup := 0
	for nm in ["foot_l", "foot_r", "hand_l", "hand_r", "knee_l", "knee_r", "trunk"]:
		o.append(1.0 if _contacts[nm] else 0.0)
	for nm in ["hand_l", "hand_r", "knee_l", "knee_r"]:
		nsup += 1 if _contacts[nm] else 0
	o.append(head_y)
	o.append(pelvis_y)
	var viol := 0.0
	for i in _dofs.size():
		viol = maxf(viol, maxf(_q[i] - _hi[i], _lo[i] - _q[i]))
	var rel := com - base
	_extras = PackedFloat32Array([rel.x, rel.y, rel.z, comv.x, comv.y, comv.z, head_y, pelvis_y, bt.z.dot(Vector3.UP),
		bt.y.dot(Vector3.UP), _energy_step, energy_total, 1.0 if fallen else 0.0, 1.0 if _contacts["trunk"] else 0.0,
		float(nsup), maxf(viol, 0.0)])
	_energy_step = 0.0
	return o


## Extras from the last get_observation(): EmbodiedBodySpec.EXTRA_NAMES (COM position is relative to this node).
func get_extras() -> PackedFloat32Array:
	return _extras.duplicate()


## Named telemetry (fresh observation) for agents, debugging and UI.
func get_telemetry() -> Dictionary:
	var o := get_observation()
	var n := _dofs.size()
	var names := dof_names()
	var q := {}
	var qd := {}
	for i in n:
		q[names[i]] = snappedf(o[i], 0.0001)
		qd[names[i]] = snappedf(o[n + i], 0.0001)
	var k := 2 * n
	var e := _extras
	return {"tick": tick, "time_s": snappedf(float(tick) / float(Engine.physics_ticks_per_second), 0.001), "pose": pose,
		"joint_angles": q, "joint_velocities": qd,
		"imu": {"up": [o[k], o[k + 1], o[k + 2]], "forward": [o[k + 3], o[k + 4], o[k + 5]], "gyro": [o[k + 6], o[k + 7], o[k + 8]]},
		"com": {"position": [e[0], e[1], e[2]], "velocity": [e[3], e[4], e[5]]},
		"contacts": _contacts.duplicate(), "head_height": e[6], "pelvis_height": e[7], "chest_up": e[8], "spine_up": e[9],
		"energy_step": e[10], "energy_total": e[11], "fallen": fallen, "upright": upright, "action_mode": action_mode,
		"policy": policy.name if policy != null else "", "policy_enabled": policy_enabled,
		"observation": Array(o), "obs_names": Array(EmbodiedBodySpec.obs_names())}
