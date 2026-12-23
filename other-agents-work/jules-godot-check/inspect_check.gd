extends SceneTree
# Inspect-view check (Graphy 2): load each *_inspect.glb, find InspectPivot, frame it with the README camera numbers, shoot 3 yaws.
var items := [
	# file, fov, distance (m from pivot), pitch deg, yaws
	["carved_bird_inspect", 30.0, 0.25, -18.0, [0.0, 55.0, 150.0]],
	["notebook_name_log_closed_inspect", 30.0, 0.40, -40.0, [0.0, 35.0, 140.0]],
	["notebook_name_log_open_inspect", 30.0, 0.60, -55.0, [0.0, 20.0, -20.0]],
]
var ii := 0; var yi := 0; var frames := 0
var rt: Node3D; var cam: Camera3D; var cur: Node3D; var pivot: Node3D
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func _initialize() -> void:
	rt = Node3D.new(); get_root().add_child(rt)
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true
	var sun := DirectionalLight3D.new(); rt.add_child(sun); sun.rotation_degrees = Vector3(-45, -35, 0); sun.light_energy = 1.4; sun.light_color = Color(1.0, 0.95, 0.88); sun.shadow_enabled = true
	var fill := DirectionalLight3D.new(); rt.add_child(fill); fill.rotation_degrees = Vector3(-20, 140, 0); fill.light_energy = 0.35; fill.light_color = Color(0.75, 0.85, 1.0)
	var we := WorldEnvironment.new(); var env := Environment.new(); we.environment = env; rt.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.17, 0.18, 0.21)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.8, 0.85, 1.0); env.ambient_light_energy = 0.45
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var floor_ := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(3, 3); floor_.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.32, 0.30, 0.30); fm.roughness = 0.9; floor_.material_override = fm; rt.add_child(floor_)
	_load()
func _load() -> void:
	if cur: cur.queue_free()
	var it: Array = items[ii]
	cur = (load("res://props/quiet/%s.glb" % it[0]) as PackedScene).instantiate(); rt.add_child(cur)
	pivot = cur.find_child("InspectPivot", true, false)
	print("ITEM ", it[0], " pivot=", pivot != null, " pivot_local=", pivot.position if pivot else Vector3.ZERO)
	yi = 0; frames = 0
func _process(_d: float) -> bool:
	frames += 1
	var it: Array = items[ii]
	if frames == 1:
		pivot.rotation_degrees.y = it[4][yi]     # the spin the inspect view would do: rotate InspectPivot only
		var c: Vector3 = pivot.global_position
		cam.fov = it[1]
		var p: float = deg_to_rad(it[3])
		cam.position = c + Vector3(0, -sin(p) * it[2], cos(p) * it[2]); cam.look_at(c)
	if frames == 4:
		var img := get_root().get_texture().get_image(); img.save_png("res://props_shots/inspect_%s_%d.png" % [it[0], yi])
		yi += 1; frames = 0
		if yi >= it[4].size():
			ii += 1
			if ii >= items.size(): return true
			_load()
	return false
