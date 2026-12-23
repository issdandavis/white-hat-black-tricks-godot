class_name PersonModel
extends Node3D
## Blocky, cartoony character (Bully-ish proportions: big head, chunky shoes).
## Call animate(delta, speed) every frame; it bobs and swings arms and legs.

var body_color := Color(0.5, 0.3, 0.9)
var accent := Color(0.2, 0.95, 1.0)
var skin := Color(0.85, 0.62, 0.45)
var hair := Color(0.15, 0.1, 0.1)
var pants := Color(0.2, 0.22, 0.35)
var display_name := ""
var hat := false

var _t := 0.0
var _arm_l: Node3D
var _arm_r: Node3D
var _leg_l: Node3D
var _leg_r: Node3D
var _torso: Node3D
var sitting := false

func _m(c: Color, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	m.specular_mode = BaseMaterial3D.SPECULAR_TOON
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emit
	return m

func _part(parent: Node3D, mesh: Mesh, pos: Vector3, c: Color, emit := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = _m(c, emit)
	mi.position = pos
	parent.add_child(mi)
	return mi

func _box(s: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = s
	return b

func _limb(pos: Vector3, size: Vector3, c: Color, tip: Color) -> Node3D:
	var pivot := Node3D.new()
	pivot.position = pos
	_torso.add_child(pivot)
	_part(pivot, _box(size), Vector3(0, -size.y / 2, 0), c)
	_part(pivot, _box(Vector3(size.x * 1.15, 0.14, size.z * 1.4)), Vector3(0, -size.y - 0.05, 0.04), tip)
	return pivot

func build() -> PersonModel:
	_torso = Node3D.new()
	add_child(_torso)
	_part(_torso, _box(Vector3(0.62, 0.62, 0.36)), Vector3(0, 1.05, 0), body_color)          # hoodie / shirt
	_part(_torso, _box(Vector3(0.64, 0.08, 0.38)), Vector3(0, 0.9, 0), accent, 1.2)          # neon stripe
	_part(_torso, _box(Vector3(0.56, 0.22, 0.34)), Vector3(0, 0.66, 0), pants)               # hips
	var head := SphereMesh.new()
	head.radius = 0.3
	head.height = 0.56
	_part(_torso, head, Vector3(0, 1.62, 0), skin)
	var hair_m := SphereMesh.new()
	hair_m.radius = 0.31
	hair_m.height = 0.4
	_part(_torso, hair_m, Vector3(0, 1.74, -0.04), hair)
	for ex in [-0.1, 0.1]:
		_part(_torso, _box(Vector3(0.07, 0.09, 0.04)), Vector3(ex, 1.64, 0.27), Color(0.05, 0.05, 0.1))
	if hat:
		_part(_torso, _box(Vector3(0.5, 0.12, 0.6)), Vector3(0, 1.9, 0.08), accent, 0.8)
	_arm_l = _limb(Vector3(-0.4, 1.32, 0), Vector3(0.16, 0.55, 0.18), body_color, skin)
	_arm_r = _limb(Vector3(0.4, 1.32, 0), Vector3(0.16, 0.55, 0.18), body_color, skin)
	_leg_l = _limb(Vector3(-0.15, 0.6, 0), Vector3(0.2, 0.5, 0.22), pants, Color(1, 1, 1))
	_leg_r = _limb(Vector3(0.15, 0.6, 0), Vector3(0.2, 0.5, 0.22), pants, Color(1, 1, 1))
	if display_name != "":
		var l := Label3D.new()
		l.text = display_name
		l.font_size = 40
		l.pixel_size = 0.006
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		l.position = Vector3(0, 2.25, 0)
		l.modulate = accent
		l.outline_size = 10
		l.outline_modulate = Color(0.1, 0.05, 0.2)
		l.no_depth_test = false
		add_child(l)
	return self

func animate(delta: float, speed: float) -> void:
	if sitting:
		_leg_l.rotation.x = -1.45
		_leg_r.rotation.x = -1.45
		_arm_l.rotation.x = -0.4
		_arm_r.rotation.x = -0.4
		_torso.position.y = lerpf(_torso.position.y, -0.45, 0.3)
		return
	_torso.position.y = lerpf(_torso.position.y, 0.0, 0.3)
	if speed > 0.1:
		_t += delta * (5.0 + speed * 1.6)
		var a := sin(_t) * clampf(speed / 4.0, 0.25, 0.9)
		_arm_l.rotation.x = a
		_arm_r.rotation.x = -a
		_leg_l.rotation.x = -a
		_leg_r.rotation.x = a
		_torso.position.y = absf(sin(_t)) * 0.06
	else:
		_t += delta * 2.0
		for p in [_arm_l, _arm_r, _leg_l, _leg_r]:
			p.rotation.x = lerpf(p.rotation.x, 0.0, 0.2)
		_torso.position.y = sin(_t) * 0.015

## Little "gesture": raise one arm (wave/offer soda), 0..1
func gesture(amount: float) -> void:
	_arm_r.rotation.x = -2.6 * amount
