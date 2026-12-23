class_name EmbodiedArena
extends Node3D
## N embodied bodies side by side on one flat ground, for training and demos (MIT, original). Bodies sit in lanes
## spacing metres apart along X and use different collision groups, so they never touch. Physics is stepped by the
## owner calling step_all() (bodies use manual_step) in a fixed order, so runs are deterministic.

var bodies: Array[EmbodiedBody] = []
var ground: StaticBody3D
var spacing := 4.0


func setup(n: int, lane_spacing := 4.0, ground_size := 400.0) -> EmbodiedArena:
	spacing = lane_spacing
	ground = StaticBody3D.new()
	ground.name = "Ground"
	ground.collision_layer = 1
	ground.collision_mask = 0
	var mat := PhysicsMaterial.new()
	mat.friction = 1.0
	ground.physics_material_override = mat
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(maxf(ground_size, n * spacing + 40.0), 1.0, ground_size)
	cs.shape = bs
	cs.position = Vector3((n - 1) * spacing * 0.5, -0.5, 0.0)
	ground.add_child(cs)
	add_child(ground)
	for i in n:
		var b := EmbodiedBody.new()
		b.name = "Body%d" % i
		b.group = i % 30
		b.build_on_ready = false
		b.manual_step = true
		b.position = Vector3(i * spacing, 0.0, 0.0)
		add_child(b)
		bodies.append(b)
	return self


func reset_all(pose: String, seeds: Array, noise := 0.0) -> void:
	for i in bodies.size():
		bodies[i].reset(pose, int(seeds[i]) if i < seeds.size() else i, noise)


func step_all(dt: float) -> void:
	for b in bodies:
		b.physics_tick(dt)
