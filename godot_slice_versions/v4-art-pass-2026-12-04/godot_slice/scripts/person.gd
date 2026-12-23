class_name PersonModel
extends Node3D
## Stylized low-poly character rig built in code (Bully-ish: big head, chunky
## shoes). Two-segment arms and legs (elbows, knees), hands, a face that blinks,
## hair styles and outfits. Call animate(delta, speed) every frame.

var body_color := Color(0.5, 0.3, 0.9)
var accent := Color(0.2, 0.95, 1.0)
var skin := Color(0.85, 0.62, 0.45)
var hair := Color(0.15, 0.1, 0.1)
var pants := Color(0.2, 0.22, 0.35)
var shoes := Color(1, 1, 1)
var display_name := ""
var hat := false
var hair_style := "short"     # short | bun | spiky | long | buzz
var outfit := "hoodie"        # hoodie | apron | tracksuit | jacket | tee
var accessory := ""           # headphones | glasses | ""
var height := 1.0

var sitting := false
var carry := false
var talking := false
var mood := 0.0               # -1 grumpy .. 1 grin

var _t := 0.0
var _blink := 2.0
var _torso: Node3D
var _hips: Node3D
var _head: Node3D
var _eyes: Array[Node3D] = []
var _mouth: MeshInstance3D
var _arm := {}   # "l"/"r" -> [shoulder, elbow]
var _leg := {}   # "l"/"r" -> [hip, knee]
var _name_label: Label3D

static var _mat_cache := {}

static func m(c: Color, emit := 0.0) -> StandardMaterial3D:
	var key := "%s|%s" % [c.to_html(), emit]
	if _mat_cache.has(key):
		return _mat_cache[key]
	var mm := StandardMaterial3D.new()
	mm.albedo_color = c
	# soft shading + a rim light so characters read against bright walls
	mm.roughness = 0.62
	mm.rim_enabled = true
	mm.rim = 0.35
	mm.rim_tint = 0.6
	if emit > 0.0:
		mm.emission_enabled = true
		mm.emission = c
		mm.emission_energy_multiplier = emit
	_mat_cache[key] = mm
	return mm

func _mi(parent: Node3D, mesh: Mesh, pos: Vector3, c: Color, emit := 0.0, scl := Vector3.ONE, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m(c, emit)
	mi.position = pos
	mi.scale = scl
	mi.rotation_degrees = rot
	parent.add_child(mi)
	return mi

static var _mesh_cache := {}

## v4 art pass: faceted low-poly limbs/torso instead of smooth capsules
## (same sizes, so the rig and animations are unchanged).
static func cap(r: float, h: float) -> Mesh:
	var hh := maxf(h, r * 2.0)
	var key := "c%.3f|%.3f" % [r, hh]
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var k := ArtKit.new()
	var y0 := -hh * 0.5
	var e := minf(r * 0.7, hh * 0.3)
	k.cyl(Vector3(0, y0, 0), r * 0.45, e, Color.WHITE, 7, r, false)
	k.cyl(Vector3(0, y0 + e, 0), r, hh - e * 2.0, Color.WHITE, 7, r * 0.94, false)
	k.cyl(Vector3(0, hh * 0.5 - e, 0), r * 0.94, e, Color.WHITE, 7, r * 0.45)
	var mesh := k.mesh()
	_mesh_cache[key] = mesh
	return mesh

static func sph(r: float) -> Mesh:
	var key := "s%.3f" % r
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var k := ArtKit.new()
	k.blob(Vector3.ZERO, Vector3.ONE * r, Color.WHITE, 9, 6, 0.0, 1)
	var mesh := k.mesh()
	_mesh_cache[key] = mesh
	return mesh

static func bx(s: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = s
	return b

func _limb(parent: Node3D, pos: Vector3, upper: float, lower: float, r: float, c_up: Color, c_low: Color, tip: Mesh, tip_c: Color, tip_off: Vector3) -> Array:
	var a := Node3D.new()
	a.position = pos
	parent.add_child(a)
	_mi(a, cap(r, upper + r), Vector3(0, -upper / 2, 0), c_up)
	var b := Node3D.new()
	b.position = Vector3(0, -upper, 0)
	a.add_child(b)
	_mi(b, cap(r * 0.9, lower + r), Vector3(0, -lower / 2, 0), c_low)
	_mi(b, tip, Vector3(0, -lower, 0) + tip_off, tip_c)
	return [a, b]

func build() -> PersonModel:
	scale = Vector3.ONE * height
	_hips = Node3D.new()
	_hips.position.y = 0.92
	add_child(_hips)
	_mi(_hips, bx(Vector3(0.46, 0.2, 0.28)), Vector3(0, 0.02, 0), pants)
	_torso = Node3D.new()
	_torso.position.y = 0.1
	_hips.add_child(_torso)
	var top_c := body_color
	_mi(_torso, cap(0.27, 0.72), Vector3(0, 0.3, 0), top_c, 0.0, Vector3(1.05, 1.0, 0.7))
	match outfit:
		"hoodie":
			_mi(_torso, bx(Vector3(0.5, 0.06, 0.38)), Vector3(0, 0.12, 0), accent, 1.2)            # neon stripe
			_mi(_torso, cap(0.16, 0.32), Vector3(0, 0.62, -0.13), top_c.darkened(0.15), 0.0, Vector3(1.4, 1, 0.8), Vector3(90, 0, 0))  # hood
			_mi(_torso, bx(Vector3(0.24, 0.12, 0.05)), Vector3(0, 0.15, 0.19), top_c.darkened(0.2))   # pocket
		"apron":
			_mi(_torso, bx(Vector3(0.42, 0.62, 0.04)), Vector3(0, 0.12, 0.2), accent)
			_mi(_torso, bx(Vector3(0.18, 0.08, 0.02)), Vector3(0.08, 0.3, 0.225), Color(1, 1, 1))     # name tag
		"tracksuit":
			for sx in [-0.2, 0.2]:
				_mi(_torso, bx(Vector3(0.04, 0.62, 0.4)), Vector3(sx, 0.3, 0), accent, 0.6)
		"jacket":
			_mi(_torso, bx(Vector3(0.14, 0.6, 0.04)), Vector3(0, 0.3, 0.19), Color(1, 1, 1))
			_mi(_torso, bx(Vector3(0.56, 0.08, 0.42)), Vector3(0, 0.62, 0), accent, 0.5)
		"tee":
			_mi(_torso, sph(0.08), Vector3(0, 0.38, 0.19), accent, 1.0, Vector3(1, 1, 0.3))
	# head
	_head = Node3D.new()
	_head.position = Vector3(0, 0.78, 0)
	_torso.add_child(_head)
	_mi(_head, cap(0.07, 0.16), Vector3(0, -0.06, 0), skin)                                   # neck
	_mi(_head, sph(0.3), Vector3(0, 0.22, 0), skin, 0.0, Vector3(1, 1.05, 0.95))
	_mi(_head, sph(0.05), Vector3(0, 0.2, 0.29), skin.darkened(0.08))                          # nose
	for ex in [-0.11, 0.11]:
		var e := Node3D.new()
		e.position = Vector3(ex, 0.27, 0.25)
		_head.add_child(e)
		_mi(e, sph(0.06), Vector3.ZERO, Color(1, 1, 1), 0.0, Vector3(1, 1.15, 0.5))
		_mi(e, sph(0.035), Vector3(0, -0.005, 0.03), Color(0.05, 0.05, 0.12), 0.0, Vector3(1, 1.2, 0.5))
		_eyes.append(e)
		_mi(_head, bx(Vector3(0.11, 0.025, 0.03)), Vector3(ex, 0.36, 0.27), hair.darkened(0.2), 0.0, Vector3.ONE, Vector3(0, 0, -8.0 * signf(ex)))
	_mouth = _mi(_head, bx(Vector3(0.12, 0.025, 0.02)), Vector3(0, 0.1, 0.28), Color(0.45, 0.12, 0.15))
	_mi(_head, sph(0.06), Vector3(-0.3, 0.2, 0), skin, 0.0, Vector3(0.5, 1, 0.8))   # ears
	_mi(_head, sph(0.06), Vector3(0.3, 0.2, 0), skin, 0.0, Vector3(0.5, 1, 0.8))
	match hair_style:
		"short":
			_mi(_head, sph(0.315), Vector3(0, 0.32, -0.04), hair, 0.0, Vector3(1, 0.6, 1))
		"buzz":
			_mi(_head, sph(0.305), Vector3(0, 0.27, -0.02), hair, 0.0, Vector3(1, 0.75, 1))
		"bun":
			_mi(_head, sph(0.315), Vector3(0, 0.3, -0.04), hair, 0.0, Vector3(1, 0.65, 1))
			_mi(_head, sph(0.13), Vector3(0, 0.55, -0.12), hair)
		"long":
			_mi(_head, sph(0.32), Vector3(0, 0.3, -0.05), hair, 0.0, Vector3(1.02, 0.7, 1))
			_mi(_head, bx(Vector3(0.6, 0.45, 0.16)), Vector3(0, 0.08, -0.2), hair)
		"spiky":
			_mi(_head, sph(0.31), Vector3(0, 0.3, -0.04), hair, 0.0, Vector3(1, 0.6, 1))
			for i in 5:
				var a := -0.5 + i * 0.25
				_mi(_head, CylinderMesh.new(), Vector3(a * 0.4, 0.5, -0.05), hair, 0.0, Vector3(0.12, 0.12, 0.12), Vector3(-20, 0, a * -40))
	if hat:
		_mi(_head, sph(0.32), Vector3(0, 0.34, -0.02), accent, 0.4, Vector3(1, 0.55, 1))
		_mi(_head, bx(Vector3(0.42, 0.04, 0.3)), Vector3(0, 0.36, 0.3), accent.darkened(0.2))
	match accessory:
		"headphones":
			_mi(_head, bx(Vector3(0.66, 0.05, 0.08)), Vector3(0, 0.52, 0), Color(0.15, 0.15, 0.2))
			for sx in [-0.31, 0.31]:
				_mi(_head, sph(0.1), Vector3(sx, 0.22, 0), accent, 1.0, Vector3(0.6, 1, 1))
		"glasses":
			for ex in [-0.11, 0.11]:
				_mi(_head, bx(Vector3(0.15, 0.1, 0.02)), Vector3(ex, 0.27, 0.31), Color(0.1, 0.1, 0.1))
	# limbs
	var sleeve := body_color if outfit != "tee" else skin
	_arm["l"] = _limb(_torso, Vector3(-0.33, 0.6, 0), 0.3, 0.28, 0.075, body_color, sleeve, sph(0.075), skin, Vector3.ZERO)
	_arm["r"] = _limb(_torso, Vector3(0.33, 0.6, 0), 0.3, 0.28, 0.075, body_color, sleeve, sph(0.075), skin, Vector3.ZERO)
	_leg["l"] = _limb(_hips, Vector3(-0.13, 0, 0), 0.42, 0.4, 0.095, pants, pants, bx(Vector3(0.17, 0.12, 0.3)), shoes, Vector3(0, -0.02, 0.06))
	_leg["r"] = _limb(_hips, Vector3(0.13, 0, 0), 0.42, 0.4, 0.095, pants, pants, bx(Vector3(0.17, 0.12, 0.3)), shoes, Vector3(0, -0.02, 0.06))
	if display_name != "":
		_name_label = Label3D.new()
		_name_label.text = display_name
		_name_label.font_size = 40
		_name_label.pixel_size = 0.006
		_name_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_name_label.position = Vector3(0, 2.3, 0)
		_name_label.modulate = accent
		_name_label.outline_size = 10
		_name_label.outline_modulate = Color(0.1, 0.05, 0.2)
		add_child(_name_label)
	return self

func set_label(text: String) -> void:
	if _name_label:
		_name_label.text = text

func _pose_leg(side: String, hip: float, knee: float) -> void:
	_leg[side][0].rotation.x = lerp_angle(_leg[side][0].rotation.x, hip, 0.35)
	_leg[side][1].rotation.x = lerp_angle(_leg[side][1].rotation.x, knee, 0.35)

func _pose_arm(side: String, sh: float, el: float, out := 0.0) -> void:
	_arm[side][0].rotation.x = lerp_angle(_arm[side][0].rotation.x, sh, 0.35)
	_arm[side][0].rotation.z = lerp_angle(_arm[side][0].rotation.z, out, 0.35)
	_arm[side][1].rotation.x = lerp_angle(_arm[side][1].rotation.x, el, 0.35)

func animate(delta: float, speed: float) -> void:
	# blink + mouth
	_blink -= delta
	var eye_y := 1.0
	if _blink < 0.12:
		eye_y = 0.15
	if _blink < 0.0:
		_blink = randf_range(2.0, 4.5)
	for e in _eyes:
		e.scale.y = eye_y
	_mouth.scale = Vector3(1.0 + 0.3 * mood, 1.0 + (absf(sin(_t * 9.0)) * 3.0 if talking else 0.0), 1)
	if sitting:
		_hips.position.y = lerpf(_hips.position.y, 0.52, 0.3)
		for s in ["l", "r"]:
			_pose_leg(s, -1.5, 1.45)
		_pose_arm("l", -0.5, -0.6, 0.15)
		_pose_arm("r", -0.5, -0.6, -0.15)
		_torso.rotation.x = lerpf(_torso.rotation.x, -0.08, 0.2)
		_t += delta * 2.0
		_head.rotation.y = sin(_t * 0.4) * 0.25
		return
	_hips.position.y = lerpf(_hips.position.y, 0.92, 0.3)
	if speed > 0.1:
		var run := clampf((speed - 3.5) / 3.0, 0.0, 1.0)
		_t += delta * (6.0 + speed * 1.3)
		var A := lerpf(0.55, 0.9, run)
		var s := sin(_t)
		_pose_leg("l", -A * s, 0.25 + maxf(0.0, cos(_t)) * (0.9 + run * 0.6))
		_pose_leg("r", A * s, 0.25 + maxf(0.0, -cos(_t)) * (0.9 + run * 0.6))
		if carry:
			_pose_arm("l", -1.3, -0.4)
			_pose_arm("r", -1.3, -0.4)
		else:
			_pose_arm("l", A * 0.8 * s, -0.4 - run * 0.9)
			_pose_arm("r", -A * 0.8 * s, -0.4 - run * 0.9)
		_hips.position.y = 0.92 - 0.04 + absf(cos(_t)) * (0.06 + run * 0.06)
		_torso.rotation.x = lerpf(_torso.rotation.x, 0.08 + run * 0.15, 0.2)
		_torso.rotation.y = sin(_t) * 0.12
		_head.rotation.y = lerpf(_head.rotation.y, 0.0, 0.2)
	else:
		_t += delta * 1.6
		var breathe := sin(_t * 1.3)
		for s2 in ["l", "r"]:
			_pose_leg(s2, 0.0, 0.05)
		if carry:
			_pose_arm("l", -1.3, -0.4)
			_pose_arm("r", -1.3, -0.4)
		else:
			_pose_arm("l", 0.05 + breathe * 0.03, -0.25, 0.08)
			_pose_arm("r", 0.05 + breathe * 0.03, -0.25, -0.08)
		_torso.rotation.x = lerpf(_torso.rotation.x, breathe * 0.02, 0.2)
		_torso.rotation.y = lerpf(_torso.rotation.y, 0.0, 0.2)
		_head.rotation.y = sin(_t * 0.35) * 0.3
		_head.rotation.x = sin(_t * 5.0) * 0.08 if talking else 0.0

## Skateboard stance (sideways on the board). crouch 0..1, lean -1..1,
## push 0..1 = back-foot kick phase (0 = not pushing).
func skate_pose(delta: float, crouch: float, lean: float, push: float) -> void:
	_t += delta * 2.0
	_hips.position.y = lerpf(_hips.position.y, 0.92 - 0.28 * crouch, 0.3)
	_pose_leg("l", -0.3 - 0.5 * crouch, 0.35 + 1.0 * crouch)
	if push > 0.0:
		_pose_leg("r", sin(push * TAU) * 0.9, 0.3 + maxf(0.0, -cos(push * TAU)) * 0.6)
	else:
		_pose_leg("r", 0.3 - 0.5 * crouch, 0.35 + 1.0 * crouch)
	_pose_arm("l", -0.2, -0.3, 0.9 + lean * 0.4)
	_pose_arm("r", -0.2, -0.3, -0.9 + lean * 0.4)
	_torso.rotation.x = lerpf(_torso.rotation.x, 0.15 * crouch, 0.2)
	_torso.rotation.y = lerpf(_torso.rotation.y, -0.45, 0.2)
	_torso.rotation.z = lerpf(_torso.rotation.z, lean * 0.25, 0.2)
	_head.rotation.y = lerpf(_head.rotation.y, -0.9, 0.2)

func clear_skate_pose() -> void:
	_torso.rotation.z = 0.0
	_head.rotation.y = 0.0

## Raise the right arm (wave / offer soda / swing), 0..1
func gesture(amount: float) -> void:
	_arm["r"][0].rotation.x = -2.6 * amount
	_arm["r"][1].rotation.x = -0.3 * amount

## Punch: right arm jabs forward, 0..1
func punch(amount: float) -> void:
	_arm["r"][0].rotation.x = -1.55 * amount
	_arm["r"][1].rotation.x = -0.1
	_torso.rotation.y = -0.4 * amount
