class_name Vehicle
extends AnimatableBody3D
## One car in the world. The car itself only knows how to look and move: a pose, a speed, lamps, wheels,
## a horn. Who drives it is a swappable VehicleDriver (AI lane-follower now; a player driver later, once
## Jules has a licence). Collides with Jules on its own physics layer (LAYER), so the camera spring ignores it.

const LAYER := 1 << 5
const GLB_MODELS := {
	"sedan": "res://assets/vehicles/car_compact_sedan_black.glb",
	"hatchback": "res://assets/vehicles/car_sport_coupe_silver.glb",
	"van": "res://assets/vehicles/truck_coastal_pickup_tan.glb",
}
static var _glb_cache: Dictionary = {}

var type := "sedan"
var spec: Dictionary = {}
var car_id := 0
var driver: VehicleDriver
var speed := 0.0             # m/s along its heading
var braking := false
var half_len := 2.3
var half_w := 0.9
var pos2 := Vector2.ZERO     # ground-plane position (x, z)
var fwd2 := Vector2(0, 1)    # ground-plane heading
var far := false
var _wheels: Array[Node3D] = []
var _glb_wheels := false
var _tail: MeshInstance3D
var _brake_on := false
var _spin := 0.0
var _vis_range := 140.0

func setup(t: String, id: int, paint: Color) -> Vehicle:
	type = t
	car_id = id
	spec = VehicleModels.TYPES[t]
	half_len = float(spec["len"]) * 0.5
	half_w = float(spec["hw"])
	name = "Car%02d_%s" % [id, t]
	collision_layer = LAYER
	collision_mask = 0
	sync_to_physics = false
	set_meta("vehicle", true)
	var used_glb := false
	if GLB_MODELS.has(t):
		var gpath: String = GLB_MODELS[t]
		if not _glb_cache.has(gpath) and ResourceLoader.exists(gpath):
			_glb_cache[gpath] = ResourceLoader.load(gpath)
		var ps := _glb_cache.get(gpath, null) as PackedScene
		if ps != null:
			var root := ps.instantiate() as Node3D
			if root != null:
				# Graphy 2 coastal vehicles face -Z; rotate PI around Y to match Vehicle +Z forward
				root.rotation.y = PI
				add_child(root)
				var stack: Array[Node] = [root]
				while not stack.is_empty():
					var cur: Node = stack.pop_back()
					if cur is Node3D and cur.name.begins_with("Wheel"):
						_wheels.append(cur as Node3D)
					for ch in cur.get_children():
						stack.append(ch)
				_glb_wheels = true
				used_glb = true
	if not used_glb:
		var body := MeshInstance3D.new()
		body.mesh = VehicleModels.body_mesh(t)
		for i in body.mesh.get_surface_count():
			if body.mesh.surface_get_name(i) == "paint":
				body.set_surface_override_material(i, VehicleModels.mat("shuttle_white") if t == "shuttle" else VehicleModels.paint(paint))
		add_child(body)
		_tail = MeshInstance3D.new()
		_tail.mesh = VehicleModels.tail_mesh(t)
		_tail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_tail)
		var wm := VehicleModels.wheel_mesh(t)
		var r: float = spec["wheel_r"]
		for az in spec["axles"]:
			for sx in [-1.0, 1.0]:
				var w := MeshInstance3D.new()
				w.mesh = wm
				w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				w.position = Vector3(sx * float(spec["track"]), r, float(az))
				add_child(w)
				_wheels.append(w)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(half_w * 2.0, float(spec["height"]) - 0.25, half_len * 2.0)
	cs.shape = bs
	cs.position = Vector3(0, 0.25 + bs.size.y * 0.5, 0)
	add_child(cs)
	if t == "shuttle":
		_shuttle_dress()
	return self

func _shuttle_dress() -> void:
	var m := VehicleModels.mat("shuttle_white")
	m.albedo_color = Color(0.94, 0.95, 0.96)
	m.metallic = 0.25
	m.roughness = 0.3
	m.clearcoat_enabled = true
	m.clearcoat = 0.7
	for sx in [-1.0, 1.0]:
		var l := Label3D.new()
		l.text = "HARBOR STATE SHUTTLE"
		l.font_size = 64
		l.pixel_size = 0.0042
		l.modulate = Color(0.06, 0.12, 0.3)
		l.outline_size = 0
		l.position = Vector3(sx * (half_w + 0.02), 0.82, -0.3)
		l.rotation.y = PI * 0.5 * sx
		l.double_sided = false
		l.shaded = true
		add_child(l)
	var d := Label3D.new()
	d.text = "CAMPUS LOOP"
	d.font_size = 48
	d.pixel_size = 0.004
	d.modulate = Color(1.0, 0.72, 0.2)
	d.outline_size = 0
	d.position = Vector3(0, 2.62, half_len + 0.02)
	d.double_sided = false
	add_child(d)

func set_vis_range(r: float) -> void:
	_vis_range = r

## Put the car on the ground at (p, heading d) and update wheels + lamps. Called by the traffic system every
## physics tick (from its driver's state).
func apply_pose(p: Vector2, d: Vector2, v: float, brake: bool, dt: float, cam: Vector3) -> void:
	pos2 = p
	fwd2 = d
	speed = v
	braking = brake
	var wb := absf(float(spec["axles"][0]) - float(spec["axles"][1])) * 0.5
	var pf := p + d * wb
	var pr := p - d * wb
	var yf := TownData.ground_y(pf.x, pf.y)
	var yr := TownData.ground_y(pr.x, pr.y)
	var y := (yf + yr) * 0.5 + 0.03
	var yaw := atan2(d.x, d.y)
	var pitch := -atan2(yf - yr, wb * 2.0)
	var dist := Vector2(cam.x, cam.z).distance_to(p)
	visible = dist < _vis_range
	global_transform = Transform3D(Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch), Vector3(p.x, y, p.y))
	if not visible:
		return
	_spin += v * dt / float(spec["wheel_r"])
	var w_spin := -_spin if _glb_wheels else _spin
	for w in _wheels:
		w.rotation.x = w_spin
	if brake != _brake_on:
		_brake_on = brake
		if _tail != null:
			_tail.material_override = VehicleModels.mat("brake") if brake else null

func front2() -> Vector2:
	return pos2 + fwd2 * half_len
