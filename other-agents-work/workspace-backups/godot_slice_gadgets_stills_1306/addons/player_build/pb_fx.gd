class_name PBFx
extends RefCounted
## SAO materialize / shatter effects for live-build pieces.
##  materialize(): ~0.35 s cyan wireframe -> solid sweep (instance uniform `progress` 0 -> 1) with an upward light band.
##  shatter():     ~0.45 s bottom-up dissolve + cyan shard burst floating upward, then the node is freed.
## Structures use one shared ShaderMaterial (sao_materialize) with per-instance uniforms; kit props keep their own
## materials and get the glow as material_overlay plus GeometryInstance3D.transparency fades.
## MIT License - original code for White Hat, Black Tricks.

const MATERIALIZE_S := 0.35
const SHATTER_S := 0.45
const GLOW := Color(0.361, 0.882, 0.902)

static var _mat_cache := {}
static var _overlay: ShaderMaterial
static var _shard_mat: StandardMaterial3D

## Shared structure material for one albedo colour.
static func structure_material(col: Color) -> ShaderMaterial:
	var key := col.to_html()
	if not _mat_cache.has(key):
		var m := ShaderMaterial.new()
		m.shader = preload("shaders/sao_materialize.gdshader")
		m.set_shader_parameter("albedo", col)
		m.set_shader_parameter("glow_color", GLOW)
		_mat_cache[key] = m
	return _mat_cache[key]

static func overlay_material() -> ShaderMaterial:
	if _overlay == null:
		_overlay = ShaderMaterial.new()
		_overlay.shader = preload("shaders/sao_materialize_overlay.gdshader")
		_overlay.set_shader_parameter("glow_color", GLOW)
	return _overlay

static func geometry(n: Node) -> Array[GeometryInstance3D]:
	var out: Array[GeometryInstance3D] = []
	if n is GeometryInstance3D and not (n is CPUParticles3D):
		out.append(n)
	for c in n.get_children():
		out.append_array(geometry(c))
	return out

static func _set_all(node: Node3D, y0: float, y1: float, p: float, dis: float) -> void:
	for g in geometry(node):
		if not is_instance_valid(g):
			continue
		g.set_instance_shader_parameter("progress", p)
		g.set_instance_shader_parameter("dissolve", dis)
		g.set_instance_shader_parameter("y_min", y0)
		g.set_instance_shader_parameter("y_max", y1)
		if g.get_meta("pb_prop", false):
			g.transparency = 1.0 - p   # materialize: 1 -> 0 ; shatter (p runs 1 -> 0): 0 -> 1
			g.material_overlay = overlay_material() if p < 0.999 or dis > 0.5 else null

## Tag prop meshes so _set_all fades them (structures fade via their shader).
static func mark_prop(node: Node3D) -> void:
	for g in geometry(node):
		g.set_meta("pb_prop", true)

static func set_progress(node: Node3D, y0: float, y1: float, p: float, dis := 0.0) -> void:
	_set_all(node, y0, y1, p, dis)

static func materialize(node: Node3D, y0: float, y1: float, duration := MATERIALIZE_S) -> Tween:
	_set_all(node, y0, y1, 0.0, 0.0)
	var tw := node.create_tween()
	tw.tween_method(func(p: float) -> void: _set_all(node, y0, y1, p, 0.0), 0.0, 1.0, duration) \
		.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	return tw

## Dissolve upward + shard burst, then queue_free(). The node should already be out of the build log.
static func shatter(node: Node3D, y0: float, y1: float, extents: Vector3, duration := SHATTER_S) -> Tween:
	for co in PBPieces._all(node, "CollisionObject3D"):
		(co as CollisionObject3D).collision_layer = 0   # gone for physics at once
	var shards := shard_burst(extents)
	node.add_child(shards)
	var tw := node.create_tween()
	tw.tween_method(func(p: float) -> void: _set_all(node, y0, y1, p, 1.0), 1.0, 0.0, duration) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_interval(0.5)
	tw.tween_callback(node.queue_free)
	return tw

static func shard_burst(extents: Vector3) -> CPUParticles3D:
	if _shard_mat == null:
		_shard_mat = StandardMaterial3D.new()
		_shard_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_shard_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_shard_mat.vertex_color_use_as_albedo = true
		_shard_mat.albedo_color = Color(0.55, 0.95, 1.0)
		_shard_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var p := CPUParticles3D.new()
	p.name = "Shards"
	var m := PrismMesh.new()
	m.size = Vector3(0.22, 0.26, 0.03)
	m.material = _shard_mat
	p.mesh = m
	p.amount = clampi(int(extents.x * extents.y * extents.z * 2.0) + 18, 18, 64)
	p.one_shot = true
	p.explosiveness = 0.85
	p.lifetime = 0.9
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = extents * 0.5
	p.position = Vector3(0, extents.y * 0.5, 0)
	p.direction = Vector3.UP
	p.spread = 35.0
	p.initial_velocity_min = 1.2
	p.initial_velocity_max = 3.2
	p.gravity = Vector3(0, 1.6, 0)
	p.angular_velocity_min = -360.0
	p.angular_velocity_max = 360.0
	p.particle_flag_rotate_y = true
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.4
	var ramp := Gradient.new()
	ramp.set_color(0, Color(0.7, 1.0, 1.0, 1.0))
	ramp.set_color(1, Color(0.36, 0.88, 0.9, 0.0))
	p.color_ramp = ramp
	p.emitting = true
	return p
